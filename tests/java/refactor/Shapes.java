package refactor;

import java.util.List;

/** The totals of the lines of an order. */
public class Shapes {

    int totalCents(List<Line> lines) {
        int sum = 0;
        for (Line line : lines) {
            sum += line.cents;
        }
        return sum;
    }

    @Override
    public int totalWeight(List<Line> rows) {
        int weight = 0;
        for (Line row : rows) {
            weight += row.cents;
        }
        return weight;
    }

    int countLines(List<Line> lines) {
        return lines.size();
    }

    int firstCents(List<Line> lines) {
        if (lines.isEmpty()) {
            return 0;
        }
        return lines.get(0).cents;
    }
}
