## Constants

Name every magic number. (Q09) Then place it by this test:

> Could someone change this value safely knowing only what the program **does**, or would they need
> to understand how the method **works**?

- **Put an implementation detail inside the method.** Make a primitive or `String` constant a local
  `final`, in UPPER_SNAKE. It is a compile-time constant, so javac inlines the value at each use.
  Make an object constant, such as a `Pattern`, `private static final`, directly above the
  constant's only method. (J1-P09, R3a-12)
- **Make a value that players or pack makers tune a field of the Config class** (under
  **Configuration**). (J1-P09)
- Keep constants that a developer changes, and that are not implementation details, at the top of
  the class.

*The place of a constant is a review judgement, with no check in `verify.py`.*
