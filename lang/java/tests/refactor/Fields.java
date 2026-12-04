package refactor;

/** The credit notes of an invoice. */
public class Fields {

    // the invoice that this credit note was issued for
    private final long creditFor;

    @SerializedName("amount")
    private final int amountCents; // the amount in cents of the currency of the invoice

    private final String label = "a { b";

    private final Runnable onSave = () -> {
        save();
    };

    enum Kind {
        // a credit note for a returned item
        RETURN,
        REFUND;

        // the label of the kind on the invoice
        private String shown;
    }

    long creditedInvoice() {
        return creditFor;
    }

    int amount() {
        return amountCents;
    }
}
