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

    var counts = std.AutoHashMap(u32, u32).init(gpa);
    defer counts.deinit();

    for (list.items) |n| {
        const check = try counts.getOrPut(n);
        if (check.found_existing) {
            check.value_ptr.* += 1;
        } else {
            check.value_ptr.* = 1;
        }
    }

    var firstThree = [_]u32{0, 0, 0};
    var it_b = counts.iterator();
    var x: u32 = 0;
    while (it_b.next()) |entry| {
        if (entry.value_ptr.* > x) {
            firstThree[0] = entry.key_ptr.*;
            x = entry.value_ptr.*;
        }
    }
    
    x = 0;
    it_b = counts.iterator();

    while (it_b.next()) |entry| {
        if (entry.value_ptr.* > x and entry.key_ptr.* != firstThree[0]) {
            firstThree[1] = entry.key_ptr.*;
            x = entry.value_ptr.*;
        }
    }
    
    x = 0;
    it_b = counts.iterator();

    while (it_b.next()) |entry| {
        if (entry.value_ptr.* > x and entry.key_ptr.* != firstThree[0] and entry.key_ptr.* != firstThree[1]) {
            firstThree[2] = entry.key_ptr.*;
            x = entry.value_ptr.*;
        }
    }

    
    var lastThree = [_]u32{0, 0, 0};
    
    it_b = counts.iterator();
    x = std.math.maxInt(u32);
    
    while (it_b.next()) |entry| {
        if (entry.value_ptr.* < x) {
            lastThree[2] = entry.key_ptr.*;
            x = entry.value_ptr.*;
        }
    }
    
    x = std.math.maxInt(u32);
    it_b = counts.iterator();

 
    while (it_b.next()) |entry| {
        if (entry.value_ptr.* < x and entry.key_ptr.* != lastThree[2]) {
            lastThree[1] = entry.key_ptr.*;
            x = entry.value_ptr.*;
        }
    }

    x = std.math.maxInt(u32);
    it_b = counts.iterator();

 
    while (it_b.next()) |entry| {
        if (entry.value_ptr.* < x and entry.key_ptr.* != lastThree[2] and entry.key_ptr.* != lastThree[1]) {
            lastThree[0] = entry.key_ptr.*;
            x = entry.value_ptr.*;
        }
    }
    var product: u128 = 1;

    for (firstThree) |n| {
        product *= @as(u128, n);
    }

    std.debug.print("{d}\n", .{product});
    
    product = 1;

    for (lastThree) |n| {
        product *= @as(u128, n);
    }

    std.debug.print("{d}\n", .{product});
}
