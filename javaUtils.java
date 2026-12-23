import java.util.HashMap;
import java.util.Map;

public class JavaUtils {

    // Helper to calculate user rank and rewards points
    public static Map<String, Object> calculateImpact(int donationAmount, int volunteerHours, int postCount) {
        int totalPoints = (donationAmount / 10) + (volunteerHours * 50) + (postCount * 20);
        String badge = "Bronze";

        if (totalPoints >= 8000) {
            badge = "Gold Social Worker";
        } else if (totalPoints >= 3000) {
            badge = "Silver Social Worker";
        }

        Map<String, Object> result = new HashMap<>();
        result.put("impactScore", totalPoints);
        result.put("badge", badge);
        return result;
    }

    public static void main(String[] args) {
        // Quick verification test for hackathon demo
        Map<String, Object> output = calculateImpact(5000, 120, 55);
        System.out.println("Java Engine Calculated Impact Score: " + output.get("impactScore"));
        System.out.println("Calculated Badge: " + output.get("badge"));
    }
}