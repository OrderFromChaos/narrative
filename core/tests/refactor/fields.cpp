// The credit notes of an invoice.
#include <vector>

namespace billing {

struct CreditNote {
    // the invoice that this credit note was issued for
    long credit_for;
    int amount;  // the amount in cents of the currency of the invoice
public:
    const char* label = "a { b";
    int total(const std::vector<int>& lines) const;
    // the lines of the note, in cents
    std::vector<int> lines;
    // exact equality
    bool operator==(const CreditNote& rhs) const;
    // copies the lines
    CreditNote& operator=(const CreditNote& rhs);
};

int countLines(const CreditNote& note) {
    return note.lines.size();
}

int totalCents(const std::vector<int>& lines) {
    int sum = 0;
    for (int line : lines) {
        sum += line;
    }
    return sum;
}

int totalWeight(const std::vector<int>& rows) {
    int weight = 0;
    for (int row : rows) {
        weight += row;
    }
    return weight;
}

}  // namespace billing
