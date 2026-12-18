# Calendar heatmap legend

Turn a CSV of daily counts into a Vega-Lite 5 calendar heatmap or a matching daily table. A recorded zero has its own color. An omitted day or a blank count appears as **No data**. The command runs offline with Python 3.8+ and the standard library.

```sh
python calendar_legend.py counts.csv --start 2028-02-26 --end 2028-03-03 > calendar.vl.json
python calendar_legend.py counts.csv --start 2028-02-26 --end 2028-03-03 --format csv
python -m unittest -v test_calendar
```

Open the JSON in a Vega-Lite 5 renderer. All chart data is embedded. The CSV output gives every day's exact count and a text legend, which can be published alongside the chart. The sample records **0** on February 26 and has no observation for February 29. Both dates appear in the chart and table.

## Data conventions

- Use one `date,count` row per local calendar date. Aggregate timestamps in the reporting time zone first. The requested window includes both endpoints. Week 1 contains the start date, and subsequent weeks begin on Monday.
- The default positive upper bounds are 3 and 7. The legend reads **0, 1–3, 4–7, 8+, No data**. Use `--cutoffs 2 9` to set different inclusive bounds. Counts must be nonnegative integers representable exactly in JavaScript.
- Duplicate dates, invalid Gregorian dates and malformed counts produce an input error. Valid observations outside the display window stay outside the export.

To try different fills and export the equivalent palette as CSS or Tailwind tokens, use the [interactive calendar heatmap legend exporter](https://colorharmonyguide.com/resources/practical-guides/calendar-heatmap-quantized-color-legend-exporter.html). [Vega-Lite encoding documentation](https://vega.github.io/vega-lite/docs/encoding.html)

Code, tests and example data are MIT licensed.
