import java.util.Scanner;

public class practices {
    public static void main(String[] args) {
    Scanner in = new Scanner(System.in);

        System.out.print("The first number: ");
            double num1 = in.nextDouble();
        System.out.print("The second number: ");
            double num2 = in.nextDouble();
        System.out.print("The fourth number: ");
            double num3 = in.nextDouble();
        double sumOfNums = num1+num2+num3;
        double numCount = 3;
        double averageNum = sumOfNums/numCount;
        System.out.println(averageNum);
        
    }
}