# One page per race day (founder, 6 Nov 2026: "lets do that for all days moving forward")

Every race day gets ONE artifact: the day's bets taken at the open from every meeting (top), a Game day tab running every
meeting's races in jump order, then each meeting's full sheet page under its own tab. Built by
research/form_gbm/day_page.py from the meeting pages (scratchpad pages/<YYYYMMDD><track>-market.html) and race_times.py's
output for the day; rebuilt and republished to the SAME URL every time a meeting page is rebuilt (pricing, 9:30am
re-price, settling). A meeting the rules keep on paper is named so, e.g. "Balnarring (paper)".

    python day_page.py pages/<YYYYMMDD>-day.html "Saturday 7 Nov: Flemington, Geelong" \
        "Flemington=pages/20261107flemington-market.html@times.md" "Geelong=pages/20261107geelong-market.html@times.md"

| Day | Day page | Meeting pages |
|---|---|---|
| Fri 6 Nov | https://claude.ai/artifact/6BKUvbtyb3tEdB1aaQRjSN | Warrnambool W3P9Kqos5UV9vUow9jcG9J, Cranbourne AvAe455u9EcuVh2auYMYYn |
| Sat 7 Nov | https://claude.ai/artifact/6CRFcxkimi3VKvKTDnKfjJ | Flemington PmmAonDNth57w9t6WrLu14, Geelong KxfoC1egzmhSzboJsf7nq3, Balnarring (paper) TSQ99aFGvBQefyZjPV6tX2 |
| Sun 8 Nov | https://claude.ai/artifact/3JXGEaqtWD6BWMHbTypi7p | Ararat TfZ5fyyi5WL5SEdhh2swQ6 |
| Mon 9 Nov | https://claude.ai/artifact/Dq3vc1zPPma8nmtKnceYUu | Hamilton 46dj1Wf9Ff5Y31cdup9yRU |
| Tue 10 Nov | https://claude.ai/artifact/YHGy8d8K3W5ECzCCrbgP8f | Mornington Xr8qgNxZdhraUL9c3w63bY |
| Wed 11 Nov | https://claude.ai/artifact/AaChdeRZH8mSpwcZLGyx7e | Ballarat WXrtczNxaAj1PnW6zrVzb7 |
| Thu 12 Nov | https://claude.ai/artifact/FAxSpXb1m6R7EbuCKKQkiK | Seymour CyoPhaaBWcSATT2gUCnfna |
| Fri 13 Nov | https://claude.ai/artifact/XSphxFyR76aD3KLeNW6NMF | Pakenham, Geelong (on the day page) |
| Sat 14 Nov | https://claude.ai/artifact/AAoLQZosrkFrBLz3NnaUqt | Sandown (on the day page), Dunkeld (paper) AcdT6xxTmHXF4stSx3Vj1z, Yea (paper) VhTRfTD3hoU7wwb9QRZVJP |
| Sun 15 Nov | https://claude.ai/artifact/QkjrfewVVs9hywgkDQ9vAQ | Donald (provisional) SswFCLTk8KfhrtHQFtg8D1, Moe (provisional) C3mZgX1xxMBsjhS2xzHJk8 |
| Mon 16 Nov | https://claude.ai/artifact/5kAkfjJfp86AQnzDHxP5XY | Wangaratta (provisional) LxbN5sTYtMpQa3w86KrZRM |
| Tue 17 Nov | https://claude.ai/artifact/8y332uB87yzoTcbjwCicTX | Kyneton (provisional) WSooh1s2mdG4ob4cXfVYWf |
| Wed 18 Nov | https://claude.ai/artifact/YGKth7kN6feNdFa7QNZZiQ | Sandown (provisional) 9mQbinWLpfarRsXBJpMMGx |
| Thu 19 Nov | https://claude.ai/artifact/JRzQgaU9LfmnfiLHkepfue | Mornington (provisional) JKTTX36vqibr33o8HREG7w |
| Fri 20 Nov | https://claude.ai/artifact/WAuFuR9saKpRitDBqJbrgg | Pakenham (provisional) ARrfabN7UCmM55aguCjrVH, Swan Hill (provisional) G8WUwc3erH8MJDsKigtc1z |
| Sat 21 Nov | https://claude.ai/artifact/JWuKs2VYm2qnSj3deyPsf7 | Cranbourne (provisional, Soft) QexuLKBE21fP89iKR4Fy1H, Healesville (paper) CmTHYE8j95BJf7CeZgnEn4, Penshurst (paper, Soft) BVuNZTt7ak8BKBB2La3C4N, Tatura (provisional, Soft) Qi6EoNBHNS8TZgzkPvNfFc |
| Sun 22 Nov | https://claude.ai/artifact/HV1yMbN7sdCy8VyVtWSDkr | Kilmore (provisional, Soft) 5oG4Q6xjTwegtoVUYyvzSe |
| Tue 24 Nov | https://claude.ai/artifact/UruPK19MUguS7UNxs7FySN | Ararat (paper) RQEex9isUWCDecZJnCHBEQ |
| Wed 25 Nov | https://claude.ai/artifact/6mjSDMTgcLo1JTTUZwEMsB | Geelong (provisional) L7QpyayLPxRqjojDA2bCNm |
| Thu 26 Nov | https://claude.ai/artifact/3B1CTLcoNhm1hZwbHnpUq5 | Mornington (provisional) 55qjoqLFERjjkPJPCi7JxC |
| Fri 27 Nov | https://claude.ai/artifact/S5NyyMkK666tTNqN9TP52W | Pakenham Park (provisional) LWwAJDMnq28nP1QHGk64kA; Wodonga (provisional) SSvnwtQJixoawMMqfDs44Y |
| Sat 28 Nov | https://claude.ai/artifact/PWhdhm6EpjXVPPVbTbqHK2 | Sandown (provisional) RcPZJ9YaYyjeqSUyWgH8wy; Woolamai (paper) KMwCFKRRnx5atMh1G9JmyY; Yarra Valley (paper) GXFFoumH86Ad68yaf6YP4b |
| Sun 29 Nov | https://claude.ai/artifact/Hf9Mpfoj1eGPk4y4HDaRGa | Traralgon (paper) Q1awyEBsZun1876EGka6et; Warrnambool (provisional) U5Cb2wQW1aeYAmjjb3vCUm |
| Mon 30 Nov | https://claude.ai/artifact/EEUUoFM7AqgecePK38ioPj | Kyneton (provisional) UsavcdmWnPQ9zTxq5zipqV |
| Tue 1 Dec | https://claude.ai/artifact/3NUZjvBbHN1T8nTmrotSVC | Bendigo (provisional) KUYhHusR4MsMbKZ8jaaYUD |
| Wed 2 Dec | https://claude.ai/artifact/8DqszY6JpEhns59wnSnpMx | Sandown (provisional) BoVvvmrjWG8uFjqy6mg3ZL |
| Thu 3 Dec | https://claude.ai/artifact/4zo9F3s9gqyELdHugzr4N3 | Geelong (provisional) GQm1V3TS3LJSv3Zm3LN38d |
| Fri 4 Dec | https://claude.ai/artifact/6dWDuH4wB3Wi5GVaXVHNx3 | Cranbourne (provisional) 4xa6JCq9b65wYeEoAxYSAF, Mornington (provisional) 5qqgiQXSDL2EcZ9BYWQVRJ |
| Sat 5 Dec | https://claude.ai/artifact/ENJXBn6KmNP2DSEouowTUD | Ballarat (provisional) DLRaGcYKkwzmWaHTsMQcWc, Balnarring (paper) X5SGXLMuSTTV4J6bzhcnNN, Wangaratta (provisional) M1AS7HYpyfJkqvb52Zcsj5 |
| Sun 6 Dec | https://claude.ai/artifact/L4sCfwYdLjoB6DV978hRKA | Werribee (paper) VaDQo4xJ6ZF9YSiYbbFQHs |
| Mon 7 Dec | https://claude.ai/artifact/P9vWJi5wkc7Lbsd22Yd6PU | Hamilton (provisional) 77Xg7DvpXAssSFpe3LDUtc |
| Tue 8 Dec | https://claude.ai/artifact/31T6vv36jgZRqc4JRn7Bx6 | Stony Creek (paper) Hk8L3HWhpBsbHrSsPSVmTx |
| Wed 9 Dec | https://claude.ai/artifact/XZ9v8M1VE47MdTjmy3daxS | Sandown (provisional) YammdXbkZsmKtMcY76SBH6 |
| Thu 10 Dec | https://claude.ai/artifact/4dpk7S4hEqPPP2wKa8nKVV | Kyneton (provisional) 5zinSyu19kQce9zt2zhtAB |
| Fri 11 Dec | https://claude.ai/artifact/1eCcbnonALfeSpSLreyqfG | Cranbourne (provisional) MMRpncDcHhVmi3pgpNM4YD, Geelong (provisional) KdGFvv2oB29pM6SFN2Pc6k |
| Sat 12 Dec | https://claude.ai/artifact/V1QksdppKgJWibt55GZUjt | Healesville (paper) GsHpeRWswxaZj95D5REf3y, Pakenham Park (provisional) PENYcTckd3jC9zJv9n6sxp, Stawell (paper) 74a8cj7UA4tGqYvBrFxmcb |
| Sun 13 Dec | https://claude.ai/artifact/VgDDdQiV4QcDFkKoJPhc4U | Bendigo (provisional) KYhuDKDG4A7vRDmH2bHn3Q, Moe (provisional) QiCueqadzN8wT3nxZy1Xf4 |
| Tue 15 Dec | https://claude.ai/artifact/DHxJvgg6LqTbRAw164Jwdw | Terang (paper) 5Bft1nVGvDzZ2XnnQr5V69 |
| Wed 16 Dec | https://claude.ai/artifact/N5YDEL8S397GmgUQauH3ws | Mornington (provisional) 185kxURcCxWeqpmTUWgXrq |
| Thu 17 Dec | https://claude.ai/artifact/SpG1RX9uUJ7tFYmPaxutX2 | Seymour (provisional) HKjwYpwfz1YaAGXwYk5Fqq |
| Fri 18 Dec | https://claude.ai/artifact/Bg3xbbwj6pGJrup8i7ZXxw | Cranbourne (provisional) QiUtnFK5MitUbvuSUMQZDK, Yarra Valley KSMLsqoFrbyjT9egKneHGv |
| Sat 19 Dec | https://claude.ai/artifact/Va3pB8cEuFGJG9gvg9gYXC | Colac (provisional) VqNW6Lcb3kKpLEDtD7msBG, Sandown (provisional) EYubmGViuUBadZYLFfe1hk, Woolamai AGJJrQBBDrUZmgABoVQgiF |
| Sun 20 Dec | https://claude.ai/artifact/V5K9s9HedutN1LkCYCyzQJ | Horsham (provisional) 9XoK2e9njvkRCz7zqkWaMp, Moe (provisional) RkapYvy7do3ZznzrtnFNC7 |
| Tue 22 Dec | https://claude.ai/artifact/MCLwVmBLx6fovdfSwzWK64 | Wangaratta (provisional) XgqKgFqEw8KzjU3ar7vkHW |
| Wed 23 Dec | https://claude.ai/artifact/KWQJiFN4kW6DJhxtAtqL6s | Sandown (provisional) 2gtQ3nAcaqBx15B9ia4ssE, Wangaratta (provisional, moved from Tue 22 Dec) 4mriyJekFNxWKxt9pDjbkS |
| Thu 24 Dec | https://claude.ai/artifact/DvtP3Tygb8YMqx3wMyaXJw | Werribee (provisional) L48vTXQ2oLqtXKF7GytMX7 |
| Sat 26 Dec | https://claude.ai/artifact/KexLbLDuqergjFj3cY1t8M | Sandown (provisional) SspmaQS5Qo1nY9Lo8UMdvi, Nhill (provisional) G4iUBPhKMiARQmjicLs1ji, Drouin (provisional) 371EZCFkWxz6ygWHsYX5nj |
| Sun 27 Dec | https://claude.ai/artifact/NczM3UcgzrTAwiQ2myDtgU | Seymour (provisional) VoaKbXoeJsi149TAKZjA5B, Kerang (provisional) V1P8FE3A2M1Bg2r3CwEtbf |
| Mon 28 Dec | https://claude.ai/artifact/KXCBg5i85YKfHFT2emobsX | Alexandra (provisional) DRWXTmJfvLKKFyAQCVgrRz, Stony Creek (provisional) 7rfmv7bJA82jFvzRJeRBqt |
| Tue 29 Dec | https://claude.ai/artifact/Jvbg2Fi5QgfbSqARZKuMAd | Yarra Valley L2P85dAfaqBJWbERMXc1GX |
| Wed 30 Dec | https://claude.ai/artifact/Su4nJW4rsC6yCgbjQ6jzrm | Bendigo 2wwndhhuXFM28Yfovf4r5V |
| Thu 31 Dec | https://claude.ai/artifact/FzELpvbkBWeFfpo6cgeh2A | Flemington (provisional) 93cLdt3RSTnvCraToyCGDw, Warrnambool (provisional) G8ihmk24qdtY4oZouXooJS |
| Fri 1 Jan | https://claude.ai/artifact/SDc2XjQTogXdnFVex2zKFL | Mornington (provisional) Uf677XWDyhv8aoHLi62FiY, Burrumbeet (provisional) UooLKwVyLXhNTNXo4n7VT6, Hanging Rock (provisional) LPJBnbULru3QJMiAVLZEoE |
| Sat 2 Jan | https://claude.ai/artifact/JbTYe4hGdsVa9GGHuRCkz5 | Geelong (provisional) Eyqfvmi8MXSqFftfpNpryh, Cranbourne (provisional) MC2m1NmbZhcjHjqPDF9ttU, Woolamai (provisional) FGNLi27qx5Hnuc8z2pgsWU |
| Sun 3 Jan | https://claude.ai/artifact/VuNfRZFbuFVweN2ztcHa5v | Moe (provisional) 4KVVy4gu5RhpQ84ZrWc4s1, Terang (provisional) C8Zs6aY3LWSGFzw45vXYoQ |
| Mon 4 Jan | https://claude.ai/artifact/VWHLab2PYJmv5GFeTkku9y | Seymour (provisional) JTZCybq2giDXH95NohWNjw |
| Tue 5 Jan | https://claude.ai/artifact/Q3nsTjB2gkyNX4FCKU2t9d | Hamilton (provisional) XSGCZbSFLLmcGDuSHePYGd |
