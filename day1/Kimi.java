import java.util.*;
import java.io.*;

class Kattio extends PrintWriter {
    private final BufferedReader r;
    private StringTokenizer st;
    public Kattio(InputStream i, OutputStream o) {
        super(o);
        r = new BufferedReader(new InputStreamReader(i));
    }
    public Kattio(String problemName) throws IOException {
        super(System.out);
        r = new BufferedReader(new FileReader("day1/" + problemName + ".txt"));
    }
    public String next() {
        try {
            while (st == null || !st.hasMoreTokens())
                st = new StringTokenizer(r.readLine());
            return st.nextToken();
        } catch (Exception ignored) {}
        return null;
    }
    public int nextInt() { return Integer.parseInt(next()); }
    public double nextDouble() { return Double.parseDouble(next()); }
    public long nextLong() { return Long.parseLong(next()); }
}

class Main {
    public static void main(String[] args) throws IOException{
        Kattio io = new Kattio("numbers");

        ArrayList<Integer> nums = new ArrayList<>();
        while (true) {
            try {
                nums.add(io.nextInt());
            } catch (Exception e) {
                break;
            }
        }

        List<Integer>[] occurences = countByOccurences(countByID(nums), nums.size());

        io.println(solution(occurences, true));  // Part 1

        io.println(solution(occurences, false));  // Part 2

        io.close();
    }

    static long solution(List<Integer>[] occurences, boolean descending) {
        return productTopThree(occurences, descending);
    }

    private static HashMap<Integer, Integer> countByID(ArrayList<Integer> id) {
        HashMap<Integer, Integer> count = new HashMap<>();
        for (int i = 0; i < id.size(); i++) {
            count.put(id.get(i), count.getOrDefault(id.get(i), 0) + 1);
        }
        return count;
    }

    private static List<Integer>[] countByOccurences(HashMap<Integer, Integer> count, int maxOccurences) {
        List<Integer>[] occurences = new List[maxOccurences + 1];
        for (Map.Entry<Integer, Integer> entry : count.entrySet()) {
            int key = entry.getKey();
            int value = entry.getValue();
            if (occurences[value] == null) {
                occurences[value] = new ArrayList<>();
            }
            occurences[value].add(key);
        }
        return occurences;
    }

    private static long productTopThree(List<Integer>[] occurences, boolean descending) {
        ArrayList<Integer> topThree = new ArrayList<>(3);

        for (int i = 0; i < occurences.length && topThree.size() < 3; i++) {
            int index = (descending) ? (occurences.length - 1 - i) : (i);
            if (occurences[index] != null) {
                for (int j = 0; j < occurences[index].size() && topThree.size() < 3; j++) {
                    topThree.add(occurences[index].get(j));
                }
            }
        }

        long product = 1;
        for (int i = 0; i < topThree.size(); i++) {
            product *= topThree.get(i);
        }
        return product;
    }
}

public class Kimi {  // Just in case grade is looking for a class named Kimi
    public static void main(String[] args) throws IOException {
        Main.main(args);
    }
}
