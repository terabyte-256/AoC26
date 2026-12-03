package day2;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class Jacob {
    
    public static void main(String[] args) throws IOException {
        String input = Files.readAllLines(Path.of("day2/jacobinput.txt")).get(0);
       System.out.println(distance(input));

    }

    private static int distance(String input) {
        int total = 0;
        String current = "r";
        while (input.length() > 0) {
            total += travelTo(current, input.substring(0, 1));
            current = input.substring(0, 1);
            input = input.substring(1);
        }
        return total;
    }

    private static int travelTo(String from, String to) {
        if (from.equals(to)) return 6;
        int f = 0;
        int t = 0;
        switch (from) {
            case "r":
                f = 0;
                break;
            case "o":
                f = 1;
                break;
            case "y":
                f = 2;
                break;
            case "g":
                f = 3;
                break;
            case "b":
                f = 4;
                break;
            case "v":
                f = 5;
                break;
        }
        switch (to) {
            case "r":
                t = 0;
                break;
            case "o":
                t = 1;
                break;
            case "y":
                t = 2;
                break;
            case "g":
                t = 3;
                break;
            case "b":
                t = 4;
                break;
            case "v":
                t = 5;
                break;
        }

        if (t > f) {
            return t-f;
        } else {
            return 6 - f + t;
        }
        
    }

}
