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

**Draw separate charts for steps with different people, and draw a loop as a loop.**
(R13-split-flow) The order request (shop to warehouse) and the restock request (warehouse to
supplier) get two charts. Pack, check and re-pack is a loop, and a chart of three boxes in a line
doesn't show the loop.
