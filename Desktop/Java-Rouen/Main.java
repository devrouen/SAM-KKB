import java.io.File;
import java.io.FileNotFoundException;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        try {
            File inputFile = new File("input.in");
            Scanner scanner = new Scanner(inputFile);

            int T = scanner.nextInt();
            scanner.nextLine(); // Consume the newline

            for (int t = 0; t < T; t++) {
                int D = scanner.nextInt();
                int d = scanner.nextInt();
                int P = scanner.nextInt();
                int Q = scanner.nextInt();

                long totalMoney = 0;
                int intervals = D / d;

                totalMoney += P * D; // Money printed without increment

                if (intervals > 0) {
                    totalMoney += Q * (intervals - 1) * intervals / 2 * d; // Money printed with increment
                }

                int remainingDays = D % d;
                totalMoney += remainingDays * (P + intervals * Q); // Money printed in the remaining days

                        System.out.println(totalMoney);
                        if (t < T - 1) {
                            scanner.nextLine(); // Consume the newline between test cases
                        }
            }
        } catch (FileNotFoundException e) {
            System.err.println("File not found: " + e.getMessage());
        }
    }
}
