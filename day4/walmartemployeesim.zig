const std = @import("std");

fn hasConflict(masks: [7][]u64, distance: usize) bool {
    const words = masks[6].len;

    const word_shift = distance >> 6;
    const bit_shift: u6 = @intCast(distance & 63);

    for (0..words - word_shift) |w| {
        const source = w + word_shift;

        const known = shiftedWord(masks[6], source, bit_shift);

        if ((masks[6][w] & known) == 0) continue;

        for (masks[0..6]) |mask| {
            if (mask[w] == 0) continue;

            const same_color = shiftedWord(mask, source, bit_shift);

            const different_color = known & ~same_color;

            if ((mask[w] & different_color) != 0) {
                return true;
            }
        }
    }

    return false;
}

fn barcode(input: []const u8, allocator: std.mem.Allocator) !usize {
    if (input.len == 0) return 0;
    const colors = "roygbv";
    const words = (input.len + 63) / 64;

    const storage = try allocator.alloc(u64, 7 * words);
    defer allocator.free(storage);

    @memset(storage, 0);

    var masks: [7][]u64 = undefined;

    for (&masks, 0..) |*mask, i| {
        mask.* = storage[i * words .. (i + 1) * words];
    }

    for (input, 0..) |c, i| {
        const color_idx =
            std.mem.indexOfScalar(u8, colors, c) orelse continue;
        const word = i >> 6;
        const bit: u6 = @intCast(i & 63);
        const flag = @as(u64, 1) << bit;

        masks[color_idx][word] |= flag;
        masks[6][word] |= flag;
    }

    const conflicts = try allocator.alloc(u2, input.len);
    defer allocator.free(conflicts);

    @memset(conflicts, 0);

    search: for (1..input.len + 1) |k| {
        var d: usize = k;

        while (d < input.len) : (d += k) {
            if (conflicts[d] == 0) {
                conflicts[d] = if (hasConflict(masks, d)) 2 else 1;
            }

            if (conflicts[d] == 2) continue :search;
        }

        return k;
    }
    return input.len;
}

fn shiftedWord(mask: []const u64, word: usize, shift: u6) u64 {
    const current = mask[word];

    if (shift == 0) return current;

    const next = if (word + 1 < mask.len)
        mask[word + 1]
    else
        0;

    const carry: u6 = @intCast(64 - @as(usize, shift));

    return (current >> shift) | (next << carry);
}

pub fn main(init: std.process.Init) !void {
    const allocator = init.gpa;

    const input = try std.Io.Dir.cwd().readFileAlloc(
        init.io,
        "input.txt",
        allocator,
        .limited(1024 * 1024),
    );
    defer allocator.free(input);

    var it = std.mem.tokenizeAny(u8, input, "\r\n");
    var total: usize = 0;

    while (it.next()) |line| {
        total += try barcode(line, allocator);
    }

    std.debug.print("{d}\n", .{total});

    var write: usize = 0;

    for (input) |c| {
        if (c == '\n' or c == '\r') continue;

        input[write] = c;
        write += 1;
    }

    const total2 = try barcode(input[0..write], allocator);

    std.debug.print("{d}\n", .{total2});
}
