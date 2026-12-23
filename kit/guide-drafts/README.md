# Guide drafts waiting for a PR

The weekly guide task drafted these on Dec 23, 2026 but could not push to the site repos
(the scheduled task only had access to dunong-hub). Each file is a ready git commit.

To turn one into a PR, in the site repo:

    git checkout -b guide/<slug> origin/main
    git am /path/to/<file>.patch
    git push -u origin guide/<slug>

- dunong-bantay_travel-booking-scam.patch → /gabay/travel-booking-scam and /en/guides/travel-booking-scam
- dunong-laro_love-of-god-youth-night-bible-games.patch → /guides/love-of-god-youth-night-bible-games/
