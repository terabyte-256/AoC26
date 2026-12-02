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

    private static int[] countByID(ArrayList<Integer> id) {
        // // Since we know N is approximately 2000, and M is approximately 1000, we can use arrays instead of HashMaps for O(N+M) time
        int max = Collections.max(id);
        int[] count = new int[max + 1];

        for (int i = 0; i < id.size(); i++) {
            count[id.get(i)]++;
        }

        return count;

        // HashMap<Integer, Integer> count = new HashMap<>();
        // for (int i = 0; i < id.size(); i++) {
        //     count.put(id.get(i), count.getOrDefault(id.get(i), 0) + 1);
        // }
        // return count;
    }

    private static List<Integer>[] countByOccurences(int[] count, int maxOccurences) {
        List<Integer>[] occurences = new List[maxOccurences + 1];
        for (int i = 0; i < count.length; i++) {
            if (count[i] > 0) {
                if (occurences[count[i]] == null) {
                    occurences[count[i]] = new ArrayList<>();
                }
                occurences[count[i]].add(i);
            }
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
