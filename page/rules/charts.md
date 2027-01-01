## Charts

**Make a chart stand alone.** (R13-chart-standalone, R13-chart-frame) Give each chart a title, a
label with units on each axis, and a legend inside the chart. Define the marks in the legend, and
keep the caption free of mark definitions. A reader can forward a chart alone, so a label must not
have `as before`, `current` or `previous candidate`.

**Draw gridlines.** (R13-gridlines) Draw gridlines on each chart at the ticks of each axis. Draw
gridlines in a light colour behind the data. When a chart doesn't have gridlines, a reader can't
read a value off a point or a line.

**Title a chart with the quantities and events plotted, exactly.** (R13-chart-title,
R13-title-window) `Delay vs. rainfall`. Name which events and which time window the chart covers.
`Bus delays before a breakdown` → `Bus delays around 5 breakdowns on route 12`. When the title has
`a`, the reader can't tell one breakdown from each breakdown, and `before` is wrong for a window on
both sides of each breakdown. Use the subtitle for the scale only, such as `log scale`. Keep legend
labels short, with a qualifier in parentheses, such as `05-14 detour (planned)`.

**Label axes in physical units.** (R13-chart-units) `GPS field 7` → `Minutes late`.

**Make a series for each group that you compare, and pool the readings of each source in the series
of the group.** (R13-pool) Draw route 12 and route 40 as two series, or weekdays and weekends. Pool
GPS readings with driver reports, and readings of the March export with readings of the April
export, in the series of each group. Put the source of each reading in a footnote.

**Style an HTML page in one dark theme, unless the user asks for a light theme.** (R14-dark-only)
Leave out light colours and `prefers-color-scheme` rules, and check the contrast of each colour
against the dark background only.

**Highlight the syntax of each code block on an HTML page.** (R14-code-highlight) Name the language of each block,
such as `class="language-java"`, load highlight.js 11.9.0 from cdnjs, and paste `${CLAUDE_SKILL_DIR}/a11y-dark.css`
into the `<style>` of the page. Each colour of the `a11y-dark` theme has a contrast of at least 7:1 on the theme's
background.

**Keep the standard colour of a value, such as green for added lines and red for removed lines of a diff.**
(R14-standard-colour) GitHub and `git diff` show added lines in green and removed lines in red, so a reader expects
those colours on a count of changed lines. Write `+363 −67` with `+363` in green and `−67` in red. Show a failed test in
red and a passed test in green by the same rule.

**Give each item of a set one colour, and use that colour for the item in the cards, tables and
charts of the page.** (R14-item-colour) Give four causes of late buses four colours, and give `late
starts` one colour on the card, table and chart.

**Give each data series a different colour.** (R13-series-colour) Keep the colour of each series far
in hue from the colour of each other series on the page. Next to red breakdown markers, a reader
takes an orange delay line for part of the same series. A colour for a status, such as red for an
error, may repeat across the page.

**Keep the marks readable.** (R13-chart-marks) Draw each mark clear of other marks. Use one size
scale across the series. Draw each mark at one size, whatever the number of readings at the mark.
When large dots for busy stops sat over small squares for quiet stops, a correct average looked
wrong. For a summary line, give the reason for the mean over the median.

**Leave out a label for a feature that the chart shows plainly**, such as `where a threshold would
lie`. (R13-chart-obvious)

**Leave out a label for a feature that the chart shows plainly**, such as `where a threshold would
lie`. (R13-chart-obvious) Delete a bare date such as `the 3rd` on a chart. The reader can't tell
which event happened on the date. (R13-annotation)

**Draw an uncertain interval as a shaded region.** (R13-chart-interval) The first day of the new
timetable lies between 05-08 and 05-12, so shade the span on the chart. A reader takes a line at one
date for a known date.

**Drop points that don't bear on the question.** (R13-chart-points) Take trips cancelled before
departure off the delay chart.

**Chart each relevant variable, and include the reference series for a comparison.**
(R13-chart-variables) Chart the delay of each route, and don't chart the busiest route alone. In a
chart of a test or a change, plot readings from before the test or change too, so the reader sees
the change against earlier readings. (R13-before)

**Add new data to each chart on the question.** (R13-update-all) When new data arrives on a
question, add the data to each chart and table on the question, and update the date range in each
title. A reader takes a chart with an older date range for a stale chart.
