/** The totals of the lines of an order. */
export class Order {
  // the order that this refund was issued for
  private refundFor: number;

  /**
   * Read the plan from the plan file of the machines.
   * @param path the path of the plan file of the machines
   */
  totalCents(lines: Line[], start = 0): number {
    let sum = start;
    for (const line of lines) { sum += line.cents; }
    return sum + this.refundFor;
  }

  /**
   * Read the plan from the plan file of the machines.
   * @param path the path of the plan file of the machines
   */
  totalWeight(rows: Line[], base = 0): number {
    let weight = base;
    for (const row of rows) { weight += row.cents; }
    return weight + this.refundFor;
  }
}

const label = `total: ${1 + 2}`;
