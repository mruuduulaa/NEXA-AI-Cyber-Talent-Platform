import java.security.MessageDigest;
import java.util.HashMap;

public class Auth {
    static HashMap<String, String> users = new HashMap<>();

    // Password ko hash karna - taaki plain password save na ho
    public static String hash(String password) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        byte[] bytes = md.digest(password.getBytes());
        StringBuilder sb = new StringBuilder();
        for (byte b : bytes) sb.append(String.format("%02x", b));
        return sb.toString();
    }

    public static void register(String username, String password) throws Exception {
        users.put(username, hash(password));
        System.out.println("User Registered: " + username);
    }

    public static boolean login(String username, String password) throws Exception {
        String stored = users.get(username);
        if (stored == null) return false;
        return stored.equals(hash(password));
    }

    public static void main(String[] args) throws Exception {
        register("cosmia", "nexa123");
        System.out.println("Login correct password: " + login("cosmia", "nexa123"));
        System.out.println("Login wrong password: " + login("cosmia", "wrong"));
    }
}