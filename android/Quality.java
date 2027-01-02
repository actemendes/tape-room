package local.tape.room;

import java.util.Locale;

/** Target rates, not size caps. All storage figures use decimal GB. */
enum Quality {
    ECONOMY("Эконом", 1_200_000),
    BALANCED("Баланс", 2_500_000),
    HIGH("Высокое", 6_500_000);

    static final int AUDIO_RATE = 128_000;
    final String label;
    final int videoRate;

    Quality(String label, int videoRate) {
        this.label = label;
        this.videoRate = videoRate;
    }

    static Quality restore(String value) {
        for (Quality q : values()) if (q.name().equals(value)) return q;
        return HIGH;
    }

    long bytesFor(int minutes, boolean sound) {
        return (videoRate + (sound ? AUDIO_RATE : 0)) * 60L * minutes / 8L;
    }

    static String gb(long bytes) {
        return String.format(Locale.ROOT, "%.2f", bytes / 1e9).replace('.', ',') + " ГБ";
    }

    String rate() {
        return String.format(Locale.ROOT, "%.1f", videoRate / 1e6).replace('.', ',') + " Мбит/с";
    }
}
