## Logging

- **Write a log message as a constant event name with `{}` parameters.** In
  `LOG.warn("merge.rejected rejected={} total={}", rejected, total)`, the event name is `merge.rejected`. Search the
  log for the event name to get each such event. `+` and `String.format` build the message even when the log level of
  the call is disabled. `NAR111` flags a log call with `+` or `String.format` in the message. (J1-P28, Q08)

- **Get the logger of the mod once, with `LogManager.getLogger(MODID)`.** In GTNH, the logger name is the `MODID` of
  the mod, and Minecraft prints the logger name on each `latest.log` line. (J1-P29)
