## Javadoc

**Open the javadoc of each top-level type with a summary sentence about what the whole type does, or what an instance
of the type is.** Give a fact that the name doesn't give, such as the main input or output. Keep the summary sentence
when the members show the same fact. Rewrite an opening with only the words of the name, and an opening about one part
of the behaviour:
- `Invoice printer.` → `Prints invoices from one billing run to a PDF file.`
- `Invoices without a due date are printed last.` → `Prints invoices from one billing run to a PDF file.`
- `The amount is in cents.` on a record `CreditNote` → `A credit note is a refund on one paid invoice.`

In the javadoc of a top-level type, apply the cut rules of **Comments** and **Javadoc rules** only to the sentences
after the summary sentence. How the type works is in the code. Give the javadoc of a type with `main`, such as a dev
tool, a usage example, and each exit code of `main` other than 0. `NAR118` flags a top-level type without a javadoc.
(R16-type-summary, J1-F3, R5-02)

**Write for a professional developer who has the file open.** That reader knows Java, Forge, and the terms of
Minecraft modding, so `API`, `idempotent`, and `NBT` are the right words. Put one idea in each sentence. **Use one
word for one thing, and use the identifier that the code uses as that word.** (R9-09)

The prose rules for comments and javadoc are in **Comments**.
