## Data at boundaries

- **Parse untrusted input into a record in the method that reads the input**, and don't validate the fields of the
  record again. A GTNH mod reads untrusted input in these places: (J1-P20, Q02, Q14)
  - `readFromNBT`
  - a packet decode
  - a Gson load
  - a config load

- **A parsed record contains only what its input contains.** Where one input format has a field and another
  doesn't, make the component `@Nullable` on the shared record, and skip a null value in the code that uses the
  component. **Leave an absent field null, and don't fill in a default.** When code fills in a default, the output
  has a fact that the input doesn't have. (R9-01)

- **A record is the default for data.** Don't wrap a nested record in a class. In a jabel or Java 8 build, write the
  record in the form of the build, under **Rules by level** in **Scope** (J1-P21-levels). In other classes, make each
  field `final` unless code reassigns the field. `NAR141` flags a field that could be final. (J1-P21,
  R8-D11-resolved)

- **A record is shallowly immutable.** Copy each collection component in the compact constructor with `List.copyOf`
  or Guava `ImmutableList.copyOf`. In a jabel or Java 8 build, use Guava `ImmutableList.copyOf`. **Don't give a record
  an array component.** `equals()` and `hashCode()` of a record compare arrays by identity, so two records with equal
  arrays compare unequal. `NAR108` flags an array component. (J1-P22)

- For input without a schema, promote the fields that the program computes on to typed components, and put the
  remainder in one `JsonObject` or `Map<String, JsonElement>` component. Nest the remainder in one field of the output
  too. An untrusted key with the name of an output field would replace that field when code merges the remainder into
  the output object. (R4-04)
