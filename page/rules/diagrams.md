## Diagrams

**Draw an arrow for a message or a flow only.** (R13-arrow) Write a state or a condition as a note.
An arrow labelled `no orders while the shop is closed` → a note `orders taken only while the shop is
open`.

**Make the sender and the receiver of each arrow clear.** (R13-arrow-owner)
- colour the lifeline of each receiver
- in a sequence diagram taller than one screen, repeat the row of participant names
- draw a node that many arrows reach, such as a head office, as a hub in the middle, in place of
  long crossing arrows

**Give a legend for each colour, node shape, and line style.** (R13-legend) Write a legend entry for
each, such as `dashed arrow: reply` and `grey node: system outside the shop`.

**Draw each path that the argument depends on.** (R13-paths) Draw the path to the archive for the
order files, prices.csv and stock.csv, or a reader can't tell which step writes each file.

**Split or delete a catch-all node**, such as `kitchen, tills, delivery`. (R13-catch-all)

**Draw separate diagrams for steps with different people, and draw a loop as a loop.**
(R13-split-flow) Give the order request (shop to warehouse) and the restock request (warehouse to
supplier) two diagrams. Pack, check and re-pack is a loop, and a diagram of three boxes in a line
doesn't show the loop.

**Write diagram text by the rules of the page.** (R15-diagram-text) Diagram text is the text of each
node, participant, arrow, note, and group of a diagram. Name each step in diagram text by the act of
the step, and leave out a step number or a step name from another file (R13-standalone). Give each
word of diagram text the meaning that the word has in the prose of the page (R13-one-meaning).
`checks 1 to 3 on the files` → `stock, price, and address checks on the order files`.

**In a Markdown page, draw each diagram as one fence with the language `mermaid`.**
(R15-mermaid-fence) The Claude app renders the fence as the diagram, and the toggle `</>` of the
diagram switches to the source. Leave out a second copy of the diagram, such as the source in
another code block, an image of the diagram, or a list of the calls of the diagram.
