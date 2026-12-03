package day2;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

public class Jacob {
    
    public static void main(String[] args) throws IOException {
        String input = Files.readAllLines(Path.of("day2/input.txt")).get(0);
        String pt1 = new String(input);
        String pt2 = new String(input);
        System.out.println(distance(pt1)); //pt1

        String[] rPref = {"r", "v", "b", "g", "y", "o"};
        String[] oPref = {"o", "r", "v", "b", "g", "y"};
        String[] yPref = {"y", "o", "r", "v", "b", "g"};
        String[] gPref = {"g", "y", "o", "r", "v", "b"};
        String[] bPref = {"b", "g", "y", "o", "r", "v"};
        String[] vPref = {"v", "b", "g", "y", "o", "r"};

        int newlen = 0;
        String[] tar = rPref;
        String current = "r";
        while (pt2.length() > 0) {
            switch (current) {
                case "r":
                    tar = rPref;
                    break;
                case "o":
                    tar = oPref;
                    break;
                case "y":
                    tar = yPref;
                    break;
                case "g":
                    tar = gPref;
                    break;
                case "b":
                    tar = bPref;
                    break;
                case "v":
                    tar = vPref;
                    break;
            }
            for (int i = 0; i < 6; i++) {
                if (pt2.contains(tar[i])) {
                    int ind = pt2.indexOf(tar[i]);
                    pt2 = pt2.substring(0, ind) + pt2.substring(ind + 1, pt2.length());
                    current = tar[i];
                    newlen += 6 - i;
                    break;
                }
            }
        }
        System.out.println(newlen);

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
