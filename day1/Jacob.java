package day1;

import java.util.ArrayList;
import java.util.HashMap;

import java.nio.file.*;
import java.io.IOException;

public class Jacob {
    
    public static void main(String[] args) throws IOException {

        ArrayList<Integer> ids = new ArrayList<>();

        for (String line : Files.readAllLines(Path.of("day1/jacobnumbers.txt"))) {
            ids.add(Integer.parseInt(line));
        }

        HashMap<Integer, Integer> cts = new HashMap<>();
        cts.put(1, 0);
        cts.put(-1, Integer.MAX_VALUE);
        ArrayList<Integer> top = new ArrayList<>();
        top.add(1);
        top.add(1);
        top.add(1);
        ArrayList<Integer> bottom = new ArrayList<>();
        bottom.add(-1);
        bottom.add(-1);
        bottom.add(-1);

        ids.forEach(id -> {
            if (cts.containsKey(id)) {
                cts.put(id, cts.get(id) + 1);
            } else {
                cts.put(id, 1);
            }
            if (!top.contains(id)) {
                int[] lowest = {1, Integer.MAX_VALUE};
                for (int i : top) {
                    if (cts.get(i) < lowest[1]) {
                        lowest[0] = i;
                        lowest[1] = cts.get(i);
                    }
                }
                if (cts.get(id) > lowest[1]) {
                    top.remove(Integer.valueOf(lowest[0]));
                    top.add(id);
                }
            }
        });

        if (cts.get(1) == 0) cts.remove(1);

        for (int id : cts.keySet()) {
            if (!top.contains(id)) {
                int[] highest = {-1, 0};
                for (int i : bottom) {
                    if (cts.get(i) > highest[1]) {
                        highest[0] = i;
                        highest[1] = cts.get(i);
                    }
                }
                if (cts.get(id) < highest[1]) {
                    bottom.remove(Integer.valueOf(highest[0]));
                    bottom.add(id);
                }
            }
        }
        
        int pt1 = 1;
        int pt2 = 1;
        for (int i = 0; i < 3 ; i++) {
            pt1 *= top.get(i);
            pt2 *= bottom.get(i);
        }

        System.out.println(pt1 + "\n" + pt2);

    }

}
