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
        ArrayList<Integer> top = new ArrayList<>();
        top.add(1);
        top.add(1);
        top.add(1);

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
        int prod = 1;
        for (int id : top) {
            prod *= id;
        }
        System.out.println(prod);
    }

}
