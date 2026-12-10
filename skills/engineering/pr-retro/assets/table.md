**PRs by {scope}, {since} → {until}: {days} {basis}**

| Metric | Count | Per day |
|---|---|---|
| Opened | {{ created:{since}..{until} }} | {{/day created:{since}..{until} }} |
| Merged | {{ is:merged merged:{since}..{until} }} | {{/day is:merged merged:{since}..{until} }} |
| Closed without merging | {{ is:unmerged closed:{since}..{until} }} | |
| Still in draft (opened in period, draft today) | {{ is:open draft:true created:{since}..{until} }} | |
| Reverts merged ("revert" in title) | {{ is:merged merged:{since}..{until} in:title revert }} | |

Per day = count ÷ {days} {basis}; holidays count as working days. Dates are UTC.
