package local.tape.room;

public class QualityTest {
    public static void main(String[] args) {
        if (Quality.restore("") != Quality.HIGH || Quality.restore("old") != Quality.HIGH)
            throw new AssertionError("Keep original defaults");
        long[] hourly = {597600000L, 1182600000L, 2982600000L};
        for (Quality q : Quality.values()) {
            long hour = hourly[q.ordinal()];
            if (Quality.restore(q.name()) != q || q.bytesFor(60,true) != hour ||
                q.bytesFor(90,true) != hour * 3 / 2 ||
                q.bytesFor(60,false) != hour - 57600000L)
                throw new AssertionError(q);
            System.out.println(q.label+" "+q.rate()+" "+Quality.gb(hour)+" / "+Quality.gb(q.bytesFor(90,true)));
        }
    }
}
