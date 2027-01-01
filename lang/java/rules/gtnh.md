## GTNH

- **Put each user-facing string in the lang file** (`assets/<modid>/lang/en_US.lang`), and read the string through a
  localization call:
  - `StatCollector.translateToLocal(key)`
  - `StatCollector.translateToLocalFormatted(key, values)`
  - `ChatComponentTranslation`
  - MUI2 `IKey.lang(key)`
  - a wrapper of the mod around one of these calls, such as `NEIClientUtils.translate`

  `NAR113-gtnh` flags literal text in each of these calls:
  - `IKey.str`
  - `new ChatComponentText`
  - `drawString`
  - `add` of a tooltip line in `addInformation`

  Each of these calls puts the string argument on the screen as written, without a lookup in the lang file.
  (J1-S15, J1-P04-keys)

- **Don't join user-facing text with `+`.** Put `%s` placeholders in the lang entry, `%s%s` where two values are
  joined, and pass the values to the localization call. `NAR112-gtnh` flags a `+` in each of these places:
  - the arguments of `IKey.str`, `new ChatComponentText`, `drawString`, or a chat message call
  - the arguments of a localization call
  - after a localization call

  `NAR112-gtnh` checks a method with one of these names as a localization call:
  - `translate*`
  - `localize*`
  - `trans`
  - `tr`
  - `i18n`

  (J1-P04, J1-P04-keys)

  ```
  plan.machines=%s machines at %s
  ```

  ```java
  StatCollector.translateToLocalFormatted("plan.machines", count, tierName)
  ```

- **Start a computed lang key with a literal prefix**, such as `translate("chat.mode." + mode)`. `NAR112-gtnh` allows
  a `+` in the key argument of a localization call when the key starts with a literal that ends in a dot, and a
  literal of the key doesn't have a space. `NAR112-gtnh` flags `translate(name + ".enable")`. (J1-P04-keys)

- **Make deterministic order a property of the field.** Declare `SortedMap`, build a `TreeMap`, and don't sort where the
  map is read. Gson rebuilds a `SortedMap` field as a `TreeMap` on load, and a plain `Map` with keys that are not
  `String` as an insertion-ordered `LinkedTreeMap`. A `TreeMap` may take a comparator that defines a canonical key.
  (J1-S01)

- **Don't write serialized state in a draw or render method.** (J1-S02)

- **Don't allocate in a per-frame or draw method.** Reuse buffers and primitive containers. Cache the result of text
  wrapping or measuring by the identity of the source string, and compute the result again only when a dirty flag on
  the source is set:

  ```java
  if (source == wrappedFor) return;
  ```

  `NAR114-gtnh` flags `new` and `.stream()` in a `draw*` or `render*` method. (J1-S03)

- **Call optional instrumentation through an interface.** When the instrumentation is off, use a no-op
  implementation that doesn't allocate. (J1-S04)

- **Answer a lookup of one element without a scan of the whole collection.** When you can keep an invariant in the code
  that makes the lookup unnecessary, keep the invariant. Otherwise add an index. (J1-S05)

- **Write a simple behaviour plus an invariant, in place of a clever prioritisation policy.** (J1-S06)

- **For a value that a type of the codebase already models, reuse that type.** (J1-S07)

- **Don't hardcode a fix in your mod for a bug in another mod.** Name the bug in the report to the user, so the user can
  report the bug to that mod. (J1-S08)

- **Make each keybind configurable.** Register keybinds through NEI where NEI has a keybind API. (J1-S09)

- **Give NEI lookup and hover only to sprite-like surfaces, such as item stacks and pins, and never to text rows.**
  Players expect them on NEI sprites. (J1-S10)

- **Make colours with the colour API of the GUI library, such as MUI2 `Color`, and not with bit arithmetic or hex
  literals.** (J1-S11)
