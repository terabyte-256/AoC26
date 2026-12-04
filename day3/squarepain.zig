const std = @import("std");

const Row = u256;
const Vec = @Vector(4, u64);
const MAX_ROWS = 256;

inline fn popCount(bits: Vec) usize {
    const counts: @Vector(4, u16) = @intCast(@popCount(bits));
    return @reduce(.Add, counts);
}

pub fn main(init: std.process.Init) !void {
    const gpa = init.gpa;

    const input = try std.Io.Dir.cwd().readFileAlloc(
        init.io,
        "input.txt",
        gpa,
        .limited(1024 * 1024),
    );
    defer gpa.free(input);

    var grid: [MAX_ROWS]Row = @splat(0);
    var w: usize = 0;
    var h: usize = 0;

    // Parse input
    var it = std.mem.tokenizeAny(u8, input, "\r\n");

    while (it.next()) |line| {
        if (w == 0) w = line.len;

        if (line.len != w)
            return error.InvalidGrid;

        if (w > @bitSizeOf(Row) or h >= MAX_ROWS)
            return error.GridTooLarge;

        var words: [4]u64 = @splat(0);

        for (line, 0..) |cell, col| {
            switch (cell) {
                '#' => words[col / 64] |=
                    @as(u64, 1) << @intCast(col % 64),
                '.' => {},
                else => return error.InvalidCharacter,
            }
        }

        grid[h] = @bitCast(words);
        h += 1;
    }

    if (h == 0 or w == 0)
        return error.EmptyGrid;

    const n = @min(w, h);

    const left = try gpa.alloc(Vec, n * h);
    defer gpa.free(left);

    const right = try gpa.alloc(Vec, n * h);
    defer gpa.free(right);

    for (0..n) |s| {
        const shift: u8 = @intCast(s);
        const offset = s * h;

        for (0..h) |r| {
            left[offset + r] =
                @bitCast(grid[r] << shift);

            right[offset + r] =
                @bitCast(grid[r] >> shift);
        }
    }

    const rows = right[0..h];

    var count: usize = 0;

    for (1..n) |d| {
        const shifted = right[d * h ..][0..h];

        for (0..h - d) |r| {
            const squares =
                rows[r] &
                rows[r + d] &
                shifted[r] &
                shifted[r + d];

            count += popCount(squares);
        }
    }

    std.debug.print("{d}\n", .{count});

    for (1..n) |dr| {
        const shifted_c = left[dr * h ..][0..h];

        for (1..n - dr) |dc| {
            const span = dr + dc;
            const shifted_b = right[dc * h ..][0..h];

            const shifted_d = if (dc >= dr)
                right[(dc - dr) * h ..][0..h]
            else
                left[(dr - dc) * h ..][0..h];

            for (0..h - span) |r| {
                const squares =
                    rows[r] &
                    shifted_b[r + dr] &
                    shifted_c[r + dc] &
                    shifted_d[r + span];

                count += popCount(squares);
            }
        }
    }

    std.debug.print("{d}\n", .{count});
}
