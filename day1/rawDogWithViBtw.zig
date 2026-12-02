const std = @import("std");
const parseInt = std.fmt.parseInt;

pub fn main(init: std.process.Init) !void {
    const gpa = init.gpa;

    // read file
    const input = try std.Io.Dir.cwd().readFileAlloc(
        init.io,
        "numbers.txt",
        gpa,
        .limited(1024*1024),
    );

    defer gpa.free(input);

    var list: std.ArrayList(u32) = .empty;
    defer list.deinit(gpa);

    var it = std.mem.tokenizeAny(u8, input, "\r\n");

    while (it.next()) |num| {
        const n = try std.fmt.parseInt(u32, num, 10);
        try list.append(gpa, n);
    }

    // count each id
    // make lists
    // 1 for keeping track of uids -> make object? object has counter.. reference object counter

    const UID = struct {
        num: u32,
        count: i32 = 0,

        const Self = @This();

        fn bigger(_: void, a: Self, b: Self) bool {
            return a.count > b.count;
        }
    };

    var uniqueNumbers: std.ArrayList(UID) = .empty;
    defer uniqueNumbers.deinit(gpa);

    for (list.items) |n| {
        var found: bool = false;
        for (uniqueNumbers.items) |*un| {
            if (n == un.num) {
                un.count += 1;
                found = true;
                break;
             }
        }
        if (!found) {
            const new_num = UID{
                .num = n,
                .count = 1,
            };
            try uniqueNumbers.append(gpa, new_num);
        }
    }


    std.mem.sort(UID, uniqueNumbers.items, {}, UID.bigger);

    var product: u128 = 1;

    for (uniqueNumbers.items[0..@min(3, uniqueNumbers.items.len)]) |n| {
        product *= @as(u128, n.num);
    }

    std.debug.print("{d}\n", .{product});

    const len = uniqueNumbers.items.len;
    product = 1;

    for (uniqueNumbers.items[len-3 .. len]) |n| {
        product *= @as(u128, n.num);
    }

    std.debug.print("{d}\n", .{product});
}
