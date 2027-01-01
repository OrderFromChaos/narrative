## Configuration

- **Make a value that players or pack makers tune a field of the mod's Config class**, from Forge `Configuration` or
  GTNHLib `@Config`. Don't write the value as a literal, or as a field of another class. (J1-P30)
- **When several implementations of a feature trade time for quality, make all of them read one setting.** For example,
  multiply each solver's budget by one `solverEffort` setting. Give the setting the levels High, Medium, and Low.
  (J1-P30)
- Turn third-party log noise off globally, with a debug setting to turn the noise on. Don't save and
  restore the log level around each call. (J1-P30)
- Don't read an environment variable or a system property for behaviour. (J1-P30, R3a-02)
