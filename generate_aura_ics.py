#!/usr/bin/env python3
"""Publish verified AURA service windows for 8310 Tranbjerg J. Standard library only."""
import argparse
import datetime as dt
import json
from pathlib import Path
import re
import urllib.request
from zoneinfo import ZoneInfo

SOURCE = 'https://www.aura.dk/driftsinfo/internet/'
ZONE = ZoneInfo('Europe/Copenhagen')


def records(html):
    match = re.search(r'<script\b[^>]*\bid=[\"\']__NUXT_DATA__[\"\'][^>]*>(.*?)</script>', html, re.S)
    if not match:
        raise ValueError('AURA data missing; keeping previously published calendar')
    data = json.loads(match[1])
    result = []
    for item in data:
        if isinstance(item, dict) and {'id', 'startDate', 'endDate', 'affected', 'information', 'cause', 'isWorkScheduled', 'isCompleted'} <= item.keys():
            result.append({key: data[value] if value >= 0 else None for key, value in item.items()})
    if not result:
        raise ValueError('No AURA records found; refusing to publish an unverified empty calendar')
    return result


def window(record):
    # The source stores dates at midnight. Its Info field supplies the service hours.
    start = dt.datetime.fromisoformat(record['startDate'])
    end = dt.datetime.fromisoformat(record['endDate'])
    if start.time() != dt.time() or end.time() != dt.time():
        raise ValueError('Source date format changed; verify time semantics before publishing')
    hours = re.findall(r'(?:servicevinduet\s+er\s+)?fra\s+kl\.?\s*(\d{1,2})[:.](\d{2})\s+til\s+kl\.?\s*(\d{1,2})[:.](\d{2})', record['information'], re.I)
    if len(hours) != 1:
        raise ValueError(f"Ambiguous or missing service hours: {record['id']}")
    h1, m1, h2, m2 = map(int, hours[0])
    start = dt.datetime.combine(start.date(), dt.time(h1, m1), ZONE)
    end = dt.datetime.combine(end.date(), dt.time(h2, m2), ZONE)
    if end <= start or end - start > dt.timedelta(days=1):
        raise ValueError(f"Ambiguous service dates: {record['id']}")
    return start, end


def escape(value):
    return value.replace('\\', '\\\\').replace('\r\n', '\n').replace('\r', '\n').replace('\n', '\\n').replace(';', '\\;').replace(',', '\\,')


def fold(line):
    chunks, chunk = [], ''
    for char in line:
        if len((chunk + char).encode('utf-8')) > 75:
            chunks.append(chunk)
            chunk = ' '
        chunk += char
    return '\r\n'.join(chunks + [chunk])


def calendar(source_records):
    lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//mgrantzau//AURA Tranbjerg//DA', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:AURA internet – 8310 Tranbjerg J', 'X-WR-TIMEZONE:Europe/Copenhagen', 'REFRESH-INTERVAL;VALUE=DURATION:PT1H', 'X-PUBLISHED-TTL:PT1H', 'BEGIN:VTIMEZONE', 'TZID:Europe/Copenhagen', 'BEGIN:DAYLIGHT', 'DTSTART:19960331T020000', 'RRULE:FREQ=YEARLY;BYMONTH=3;BYDAY=-1SU', 'TZOFFSETFROM:+0100', 'TZOFFSETTO:+0200', 'TZNAME:CEST', 'END:DAYLIGHT', 'BEGIN:STANDARD', 'DTSTART:19961027T030000', 'RRULE:FREQ=YEARLY;BYMONTH=10;BYDAY=-1SU', 'TZOFFSETFROM:+0200', 'TZOFFSETTO:+0100', 'TZNAME:CET', 'END:STANDARD', 'END:VTIMEZONE']
    count, seen = 0, set()
    for record in source_records:
        if not record['isWorkScheduled'] or record['isCompleted']:
            continue
        if not re.search(r'(?<!\d)8310\s+Tranbjerg\s+J\b', record['affected'], re.I):
            continue
        if record['id'] in seen:
            raise ValueError('Duplicate AURA record ID')
        seen.add(record['id'])
        start, end = window(record)
        cause = record['cause'].strip()
        if not cause or not record['information'].strip():
            raise ValueError('Missing cause or Info')
        # AURA lastEditedDate has no timezone: do not infer one. Use a fixed valid
        # DTSTAMP and SEQUENCE derived from its revision value for stable refreshes.
        revision = dt.datetime.fromisoformat(record['lastEditedDate'])
        sequence = int((revision.replace(tzinfo=None) - dt.datetime(2000, 1, 1)).total_seconds()) + 1
        lines += ['BEGIN:VEVENT', 'TRANSP:TRANSPARENT', 'X-MICROSOFT-CDO-BUSYSTATUS:FREE', f"UID:aura-{record['id']}-8310@mgrantzau.github.io", 'DTSTAMP:20000101T000000Z', f'SEQUENCE:{sequence}', 'DTSTART;TZID=Europe/Copenhagen:' + start.strftime('%Y%m%dT%H%M%S'), 'DTEND;TZID=Europe/Copenhagen:' + end.strftime('%Y%m%dT%H%M%S'), 'SUMMARY:' + escape(f'Aura planlagt afbrydelse ({cause})'), 'DESCRIPTION:' + escape(record['information'].strip()), 'LOCATION:8310 Tranbjerg J', 'URL:' + SOURCE, 'END:VEVENT']
        count += 1
    lines += ['END:VCALENDAR']
    return '\r\n'.join(map(fold, lines)) + '\r\n', count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, help='Use saved source HTML for verification')
    parser.add_argument('--output', type=Path, default=Path('docs/aura-tranbjerg.ics'))
    args = parser.parse_args()
    if args.html:
        html = args.html.read_text()
    else:
        request = urllib.request.Request(SOURCE, headers={'User-Agent': 'AURA-Tranbjerg-Calendar/1.0'})
        with urllib.request.urlopen(request, timeout=60) as response:
            html = response.read().decode('utf-8')
    content, count = calendar(records(html))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_suffix('.tmp')
    temporary.write_bytes(content.encode('utf-8'))
    temporary.replace(args.output)
    print(f'Published {count} verified service windows to {args.output}')


if __name__ == '__main__':
    main()
