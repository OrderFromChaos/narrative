## Static state

- **Give a mutable static field a comment with the reason that the field is static**, above the field or at the end of
  the line of the field, **or make the field an instance field of the object that lives as long as the data in the
  field**, such as the world, the player, or the GUI. A comment without that reason doesn't satisfy the rule. (J1-P27,
  R2b-G1)

  A mutable static field is a non-`final` static field, or a `static final` field that is set to a mutable collection
  or map. These fields are exempt:
  - an `@Mod.Instance` field
  - a `@SidedProxy` field
  - a field of a class with `@Config`, or of a class with a name that ends in `Config` or `Configuration`
  - a logger

  `NAR110` flags a non-`final` static field, and a `static final` field set to a new collection or map, when the field
  isn't exempt and doesn't have a comment above the field or at the end of the line of the field.
