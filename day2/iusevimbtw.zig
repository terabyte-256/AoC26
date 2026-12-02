const std = @import("std");

fn counter(string: []const u8) usize {
    const colors = "roygbv";

    var prevc: u8 = 'r';
    var count: usize = 0;
    
    for (string) |c| {
        const prev = std.mem.indexOfScalar(u8, colors, prevc) orelse continue;
        const curr = std.mem.indexOfScalar(u8, colors, c) orelse continue;
        
        const distance = (curr + 6 - prev) % 6;

        count += if (distance == 0) 6 else distance;

        prevc = c;
    }
    
    return count;
}

fn rainbow(input: []const u8) usize {
    const colors = "rvbgyo";
    var counts: [6]usize = @splat(0);
    var max_idx: usize = 0;

    for (input) |c| {
        const idx = std.mem.indexOfScalar(u8, colors, c) orelse continue;
        counts[idx] += 1;
        max_idx = @max(idx, max_idx);
    }
    
    return @reduce(.Add, @as(@Vector(6, usize), counts)) * 6 - max_idx;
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
    
    
    std.debug.print("{d}\n", .{counter(input)});
    

    std.debug.print("{d}\n", .{rainbow(input)});
}
