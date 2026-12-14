# Changelog

- Generate the validated HOB QuickDraft metadata-only profile snapshot with canonical provenance, lifecycle, licensing, and deterministic replay evidence. (#325)

## [Unreleased]

- Pick recommendations and the pool's fixing count now use the colors a land
  can produce itself. A land such as Gaseous Anomaly no longer gets credit
  for mana produced by a token it creates. Colorless-only lands lose the
  mana producer role and its bonus in land ranking. A land that makes
  colorless and red mana keeps only red and loses the fixing role. (#1086)
- The Scryfall card database build reads the mana value of a reversible card,
  such as the double-sided Plains, from its front face. Scryfall gives these
  cards no top-level `cmc`, so one of them made the whole build fail and the
  scheduled profile refresh failed for every set.
- A card whose grade is borrowed from a reprint in another set now says so. The
  pick table shows "From DMU*" in the Source column, the app and the TUI name
  the set in the card details, and the explanation reads "DMU reprint GIH win
  rate" instead of "profile estimate". (#1092)
- A splash card needs a win rate no more than 1.5 points below the median of
  the pool's best 23 on-pair spells, both in picks and in the deck builder. A
  strong card such as Sheoldred no longer brings weaker cards of its color,
  such as Tenacious Drone, into the splash. A splash deck keeps at least 8
  land sources of its main color with more spells and 7 of the other. If the
  lands left cannot give the splash its 3 or 4 sources, the builder cuts the
  splash and says so in a mana note. Picks apply the same land check, so a
  card is only splash-ready when the deck could still play it.
  `scripts/measure_deck_rules.py` derives
  both rules from winning 17Lands FRA decks, and
  `experiments/splash-quality/findings.md` has the figures. (#1094)
- `draftomen-tui replay` scores picks and builds the suggested deck from the
  set profile, as the live app does. It used to read the cached 17Lands data,
  which is empty when nothing is cached, so it never chose a splash colour and
  could suggest different picks and a different deck from the app. (#1093)
- 17Lands moved its public data from the `17lands-public` S3 bucket, which now
  returns 403, to `data.17landscapes.com`. Draft and game dumps and `cards.csv`
  now download from the new host, so the scheduled profile refresh and set data
  exports work again. Augmented training finds a set's draft dumps through
  `https://www.17lands.com/api/public_datasets`, because the old catalog still
  lists the S3 links. Tests no longer download `cards.csv`.
- Splash planning and the deck builder read a land's colours from its own mana
  abilities and basic land types. Scryfall also lists mana from tokens a land
  creates, so TRK's Anomalies, such as Gaseous Anomaly, counted as a source of
  every colour although they only tap for colourless mana. The same applied to
  Three Tree City, Starfleet Academy, the LCI Caves and Treasure Cove. (#1083)
- `scripts/measure_deck_rules.py` reports how many splash land sources each
  kind of non-land fixer replaces in winning decks, reads land colours the same
  way the app does, and accepts game data that stores counts as decimals.
  Pooled across BLB, DFT, EOE, FDN, FIN and TDM, a mana creature or mana rock
  replaced about 0.2 splash land sources and a land-search spell or Treasure
  maker about 0.1. The highest single-set figure was about 0.3, for BLB's mana
  rocks. Even then it takes three or more fixers to replace one land, so the
  app keeps counting only lands as splash sources. (#1083)
- A reprint with no games in hand in its own set now borrows its rating from
  another set. 17Lands withholds win rates for thin samples, so TRK's
  bonus-sheet reprints, such as Sheoldred, the Apocalypse, had no grade, scored
  a flat DO 50, and could never be chosen as a splash card. Profile refresh now
  fills such a card from the published profile with the most games for the
  same card, preferring the same format. The borrowed rate counts for half: it
  sits halfway between that rating and the card prior, with half the
  confidence. Its rate source names the set and format it came from, so
  profiles stay readable by released versions of the app. It is graded but
  does not shift the set's grade scale, and the set's own rate replaces it as
  soon as 17Lands publishes one. (#1082)
- A card with no games in hand and no reprint rating now gets a rate estimated
  from its ALSA, fitted against the set's own cards with at least 500 games.
  The estimate is graded but does not shift the grade scale, and it can set
  and fill a splash. Its rate source marks it, so released versions read the
  profile, and the set's own rate replaces it once 17Lands publishes one.
  (#1091)

## [0.6.7] - 2026-11-20

- Cards whose 17Lands win rate is withheld for a thin sample stay in set
  profiles with their ALSA. Profile generation used to drop them, so cards
  such as TRK's Combadge showed as a bare DO 50. A profile card with no games
  in hand now uses the neutral prior adjusted by its ALSA and shows no win
  rate, and the "close pick" banner no longer fires when either of the top
  two cards has no win rate. (#1076)
- TRK basic lands no longer show as "Unknown card" in live drafts. The TRK
  card data had no basic lands, because neither Scryfall nor 17Lands lists
  their Arena ids. `scripts/patch_scryfall_arena_ids.py` has a new
  `--basic-lands` option that derives them from the collector-number offset
  every TRK card shares, and the TRK card data now holds the 20 Arena basics.
  (#1075)
- The deck builder can splash again in the app. The splash check read card
  win rates only from 17Lands data, which the app no longer loads, so no
  splash colour was ever set. It now uses the set profile's win rates when
  17Lands data is missing, and ignores profile ratings with no games in hand.
- Add Star Trek (TRK) card data and early Premier, Traditional and Pick-Two
  profiles. Scryfall has no Arena ids for TRK yet, so this one-time export
  takes the 336 Arena ids from 17Lands ratings, as was done for FRA.
- Card name matching between 17Lands and Scryfall now ignores spaces and case.
  17Lands writes "All Good Things . . ." and Scryfall writes "All Good
  Things...", so the TRK export failed on that card.
- Fix TUI backtest tests that failed at random on a busy machine, because they
  checked the result one frame after starting a command on a worker thread.
- CI now builds the website on every run. Dependabot pull requests with patch
  or minor updates merge automatically once all CI jobs pass, and CI then runs
  on `master`. Major and unknown updates stay open for review.
- The scheduled data refresh no longer pushes generated website data to
  `master` untested, and a successful refresh no longer opens a pull request.
  The publisher dispatches CI on the data branch and waits up to 20 minutes.
  It pushes to `master` only after CI passes on that exact commit, then deletes
  the branch. If CI fails or times out, `master` stays unchanged and the branch
  stays for inspection. A partial refresh still opens a pull request, and CI is
  dispatched on its branch too. The `CI` workflow can now be started by hand,
  and it runs on every pull request, including data-only ones.
- The native bundle build now passes `--no-install` to `pyside6-deploy`. PySide6
  6.12 runs `pip freeze` during deployment, and the uv environment has no `pip`,
  so every macOS and Windows bundle build failed.

## [0.6.6] - 2026-11-04

- The deck builder now plays 17 lands in every deck. It no longer drops to 16
  lands for an aggressive curve or rises to 18 for a top-heavy one. Winning
  FRA 17Lands decks played 17 lands at every curve, 66% of aggressive decks
  and 78 to 85% of top-heavy ones, and only 1 to 2% played 18. Added
  `experiments/mana-defaults`, which also measured the 7-source floor for each
  main color and the 2-symbol splash limit. Both stay, and the docs now cite
  their source. (#1018)
- Aggressive pools no longer need an `A` grade for a splash card. They use
  the same splash rule as other pools. A third of aggressive winning FRA
  17Lands decks splashed, at the same grades as other decks, and the `A` gate
  would have allowed 1% of those splashes. (#1043)
- Added `experiments/aggressive-splash`, which measures how often aggressive
  and other winning FRA 17Lands decks splash, and the grades of the cards
  they splash. A third of aggressive winning decks splash, at the same grades
  as other decks, and the `A` gate would allow 1% of those splashes. The
  findings propose dropping the gate. No app behavior changes. (#1040)
- Removed the `Splash?` speculative splash label and its 0.85 score
  multiplier. Since splashes can run on basic lands, every splash card has
  enough sources, so the label could no longer appear. The aggressive pool
  setting is now `aggressive_minimum_grade` and still needs an `A`. (#1039)
- Added `experiments/speculative-splash`, which measures when winning FRA
  17Lands drafters took the cards they splashed, their grades, and whether
  off-color picks ended up splashed, in a main color or in the sideboard. The
  findings propose keeping the current pick rule with no grade floor. No app
  behavior changes. (#1028)
- Splash cards no longer need a minimum grade. A splash card goes in when it
  beats the card it replaces, and a third-color card sets the splash color
  when its 17Lands win rate beats the weakest of the pool's best 23 on-pair
  spells. Aggressive pools still need an `A`. Of the cards that winning FRA
  17Lands decks splashed, only 17% (Premier) and 14% (Pick Two) were `A-` or
  better, and the most common grade was `C+`. (#1027)
- Splashes can now run on basic lands. A splash covers one color and up to 3
  cards. A card with one symbol of the splash color needs 3 land sources, and
  a card with two symbols needs 4. Basics of the splash color fill whatever
  the drafted dual lands do not cover, so a splash no longer needs 2 duals.
  The pick overlay and the build sheet use the same rule. In winning 17Lands
  splash decks, 14 to 22% had no dual land for the splash, and 70% of decks
  splashing a two-symbol card had 4 or more splash sources. (#1026)
- The deck builder now gives a color at least 6 land sources when a spell in
  the deck has two or more symbols of that color, such as `{1}{B}{B}`. When
  the lands cannot reach 6, the builder cuts the card and picks a
  replacement. The build sheet names the card and says whether the builder
  added basics or cut it. About 85% of such cards in winning three-color
  17Lands decks had 6 or more sources of their color. (#1025)
- The deck builder now gives each color of a three-color deck at least 4
  land sources when it splits the basics. Dual lands count toward each color
  they make, and non-land fixers do not count. The lightest color of a
  winning three-color deck had 4 or more land sources in about 90% of 17Lands
  decks. Two-color mana bases are unchanged. (#1024)
- A three-color deck is now a triad candidate only when each of its colors
  appears on at least 4 of the top 23 playable spells. A color with 1 to 3
  cards is a splash, so splash rules apply instead. 17Lands labels a third
  color with 1 to 3 cards a splash, and in 98% of three-color decks the
  lightest color has 4 or more cards. The deck builder and the pick engine
  both use the new count, and the pick engine shows it in the blocked reason,
  such as "green has 3 cards, triads need 4". The `triad_min_color_share`
  setting is gone. (#1023)
- The deck builder no longer needs three fixing pieces in the pool before it
  scores a three-color deck. Every balanced three-color deck is scored, and
  its fixing adjustment decides how much the missing fixing costs. The
  `triad_min_fixing_sources` setting is gone. (#1022)
- The deck builder now scores a three-color deck by its fixing pieces. It
  moves the 17Lands win rate of the deck by the measured gap for that piece
  count, from -18.5 points with none to +2.0 points with six or more. Two-color
  decks are unchanged, and the build sheet prints the count and the adjustment
  for each three-color deck. (#1021)
- The deck builder now sorts pool cards into land sources, non-land fixers
  and cards that do not fix. A three-color deck counts basic landcycling
  cards, any-color mana rocks and Treasure makers as fixing. It no longer
  counts Konstrari Improviser, whose token needs a second spell before it
  makes mana. (#1020)
- Add `scripts/measure_deck_rules.py`, which reads a local 17Lands game data
  file and prints the color and mana stats of winning decks, such as dual land
  counts, sources for double-symbol cards and splash card grades. It uses
  cached files only and never opens a network connection. (#1019)
- The pool summary creature and removal counts no longer jump between picks.
  After a pick they used to count every color until the next pack was scored,
  then drop back to the likely pair. They now keep counting against the last
  pair, and the GUI and TUI labels show it, such as `Creatures (WU)`, or
  `Creatures (any color)` before a pair is inferred.
- Native bundle builds now pin Python 3.14 on macOS and 3.12 on Windows, so
  a runner image that ships a newer Python cannot break the Nuitka build.
- The deck builder no longer treats a hybrid card that the pair can cast, such
  as {R/W} in a white deck, as a splash card. These cards used to sit on the
  bench with `cut: splash cap` when no splash was active. (#998)
- Suggested decks now play 15 to 17 creatures, up from a floor of 14, and
  17Lands trophy averages can no longer pull the target below 15. A pool with
  fewer castable creatures plays all of them instead of dropping the creature
  floor to 0, and the build shows a warning such as
  `Only 13 creatures available in WU`. (#999)
- The session pool state now carries land, creature and removal counts and a
  creature pace projection, and the build result carries a removal count, so
  frontends can show them. Creature and removal counts include only cards the
  likely pair can cast, and temporary taps do not count as removal. (#1000)
- The pick engine has a creature pace term. After pack 1, when the pool
  projects below 15 castable creatures, castable creatures get up to 2 extra
  points and a reason such as
  `creature needed, 9 so far, on pace for 13 of 15`. In a backtest on 800 FRA
  and 800 HOB trophy drafts, top-1 agreement was unchanged and more
  engine-drafted pools reached 15 creatures, so the term is on by default.
  (#1003)
- GUI Settings and the TUI settings have a "Creature pace bonus" switch, on by
  default and saved with the other preferences. Turning it off removes the
  creature pace reason and score change from the current recommendations. The
  pool summary still shows the creature pace line. (#1004)
- The GUI draft view now shows lands, creatures, removal and creature pace in
  the pool summary, and the build page shows the removal count in both
  layouts. (#1001)
- The TUI pool summary now shows lands, creatures, removal and creature pace
  against the 15 to 17 target, and the TUI build summary shows the removal
  count next to creatures and lands. (#1002)
- The GUI Live Draft focused intel panel now shows a "Why this score" section
  with the pick explanation, including the creature pace line when that
  setting is on. (#1013)
- A deck builder test now checks that a WU pool with 12 WU creatures and 3
  hybrid creatures castable in WU builds a deck with at least 15 creatures,
  all 3 hybrids and no splash. (#1012)

## [0.6.5] - 2026-10-27

- Pool Summary in the TUI and GUI now lists the colour combinations the
  engine weighed: the pairs among the pool's three heaviest colours and, in
  sets with common three-colour decks, their triad. Each row shows its win
  rate, the inferred row is marked, and a triad that was not eligible names
  the reason, such as `black below 20% of the pool`. (#990)
- The profile refresh now rebuilds card data with bonus-sheet cards for the
  sets each run selects, so already published card data gains the cards that
  Scryfall prints under another set. A failed 17Lands ratings fetch leaves
  that set's card data unchanged and is reported for the set. (#943)
- Hosted set profiles now rate bonus-sheet cards, such as Wilds of Eldraine's
  Enchanting Tales, using the committed card data. Scryfall prints these cards
  under another set, so the refresh used to drop their 17Lands ratings. (#944)
- The TUI and GUI now show a three-colour deck with its letters and name,
  such as `UBG Sultai`, wherever they show the inferred or built colour pair.
  Two-colour pairs look as before. The PRD and README describe three-colour
  decks and the 10% share threshold. (#981)
- The deck builder now considers the ten three-colour decks next to the ten
  pairs in sets where those decks are common. A three-colour deck qualifies
  only when each colour holds a fifth of the top spells and the pool has at
  least three dual lands, tri-lands or multicolour mana sources. It gets a
  three-colour mana base and no splash. (#980)
- Pick recommendations now treat a balanced three-colour pool as a
  three-colour deck, such as UBG, in sets where those decks are common. The
  engine does this only after pick 5, when the deck's win rate beats the
  heaviest two-colour pair and each colour holds at least a fifth of the pool
  weight. Small 17Lands samples are pulled toward the set's average
  three-colour win rate. A three-colour deck gets no splash. (#979)
- Hosted set profiles now carry a win rate for each three-colour deck without
  a splash and the share of games those decks played, in the new top-level
  `triad_profiles` and `three_color_share` keys. Small samples are pulled
  toward the set's average three-colour win rate. The schema stays at
  version 4, and released clients load these profiles without downloading
  them again. (#978)
- The 17Lands cache now keeps win rates for the ten three-colour decks without
  a splash, and the share of games those decks played. Caches written by
  earlier versions still load, with no three-colour data. (#977)
- Bonus-sheet cards such as Enchanting Tales in Wilds of Eldraine packs are no
  longer shown as unknown cards. `export-set-data SET` now adds them from the
  17Lands card ratings. (#942)
- The Microsoft Store build asks the Store for updates instead of the website,
  so Store users no longer see an update before the Store has it. The update
  dialog shows only the download link for how Draft Omen was installed:
  the Store listing, the GitHub releases page or the website. (#932)
- Dependabot groups its updates into one pull request per ecosystem and waits
  7 days after a release before proposing a new version. It now also covers
  the npm dependencies in `website/` and `extensions/`.

## [0.6.4] - 2026-10-05

- Stable GitHub Releases and the rolling development prerelease publish the
  unsigned Windows `.exe` again next to the Microsoft Store listing. The
  checksum files list it.
- On Windows, replaying a Player.log that holds several drafts of the same
  event no longer stops with "Could not append draft audit record". Draft ids
  that Draft Omen makes up for these drafts no longer contain colons, and a
  new draft whose id has a character Windows forbids in file names now fails
  with a clear error. Drafts saved earlier keep loading. (#915)
- On Windows, a draft that an earlier version saved with colons in its id
  now records audit entries and shows pick recommendations again. Its audit
  log file name uses underscores instead of colons. On macOS, an existing
  audit log with colons in its name keeps receiving new records.
- Dismissing an error that is already gone, such as with a second click on
  the dismiss button, no longer logs "Unknown session error" or shows a
  background work failure.
- The website publishes the latest released version at
  `https://www.draftomen.com/version.json`, so the desktop app can check for
  updates. The release output check fails when the file is missing or out of
  date. (#919)
- Draft Omen can check `version.json` on the website for a newer release on a
  background thread. Network errors, HTTP errors, a bad response and an
  unknown installed version log a warning and report no update. (#920)
- The desktop app checks the website for a newer release when it starts. If
  one exists, an "Update available" dialog names both versions and links to
  the website, the Microsoft Store listing and the GitHub releases page. The
  dialog appears at most once per launch, and the smoke and screenshot modes
  skip the check. (#921)
- Draft Omen now loads card data for a Quick Draft pack when the log has no
  event join or course line for that draft. Before, those packs got no
  recommendations, and `draftomen-tui watch --plain` stopped with "Shared live
  session did not score the offered pack". (#918)

## [0.6.3] - 2026-10-03

- Draft Omen no longer fails to start the live session when you have
  completed the same event more than once. It now matches a replayed pack to
  the saved draft that recorded it, or else to the most recently updated
  one. If re-reading the Arena log at startup still fails, the app shows the
  error and keeps following Arena and Moxgate drafts. (#909)

## [0.6.2] - 2026-10-03

- The Intel macOS app no longer hangs at startup with the Dock icon bouncing
  on macOS 26. On Intel Macs Draft Omen now verifies HTTPS with its bundled
  certificate file instead of the system trust store. (#905)
- A release no longer updates the website. The release workflow stops checking
  `website/package.json` and the news page. The website version and news page
  move to a separate pull request merged after the GitHub Release is
  published, so the site's macOS download links never point at a release that
  does not exist yet.

## [0.6.1] - 2026-10-03

- `draftomen-tui replay` now scores a draft with the profile for its own
  format, such as Pick-Two with a Premier fallback, instead of always the
  cached Quick Draft profile. It fetches the hosted profile when needed. The
  new `--offline-profiles` option keeps it on the local cache. (#900)
- Card data export now adds the basic lands that 17Lands `cards.csv` lists
  and Scryfall has no Arena id for. The new `export-set-data --cards-file`
  option reads a local copy instead of downloading it. The hosted Reality
  Fracture card data now has its 25 basic lands, so they read `Basic` and
  score 0 instead of showing as "Unknown card" with a neutral score. (#895)
- Pick-Two and Traditional profiles now use PremierDraft ratings and pair
  rates for cards and color pairs that have no usable data in their own
  format, as Quick Draft profiles already did. Such cards no longer get the
  neutral prior and now read `Premier*`. Older Draft Omen versions reject
  these profiles and keep their cached Pick-Two or Traditional profile until
  updated. (#896)
- A draft played before Arena logs an account id, as happens after a saved-token
  login, is now saved under the first account id that the same login reports.
  Recovery, the audit log, backtest and `draftomen-tui replay` now see that
  draft. A later login with another account does not take it over. (#894)
- When Draft Omen is not running, the Moxgate popup now shows how to start it
  from the desktop app, by choosing Moxgate in the draft source selector, as
  well as the `draftomen-tui watch --source moxgate` command. (#887)
- The Moxgate extension has the Draft Omen icon in the Chrome toolbar and on
  the extensions page. The popup shows the icon and name in a header, a green
  or red dot for whether Draft Omen is running, and follows the system light or
  dark appearance. (#885)
- The Moxgate extension now sends the latest snapshot again every 2 seconds
  while Draft Omen does not answer, so Draft Omen shows the current pack when
  it starts after the draft page is already open. It stops once Draft Omen accepts or rejects
  the snapshot, a newer snapshot replaces it, or the Moxgate page closes. The
  popup shows that the pick is waiting for Draft Omen. (#886)
- The app log now records the Arena log file being followed and, for each new
  draft, the set, event and format. It also records where card data came from,
  the cache or a download with the artifact checksum, and which ratings
  version is in use. A card image host that keeps failing logs one warning and
  a count of later failures. Preferences that cannot be loaded or saved log a
  warning. (#880)
- Fixed the macOS app failing to verify HTTPS certificates on Macs without
  Homebrew OpenSSL. Card data, ratings, 17Lands data and card images could not
  download there, because the bundled OpenSSL looked for its certificate file
  in a Homebrew folder. The app now uses the system certificate store and falls
  back to the certifi file it bundles. (#879)
- The app log now says why a hosted download failed. Card data, the sets
  manifest, ratings and the augmented model each log the URL and the cause,
  such as an HTTP status or a certificate error. A ratings refresh that ends
  with problems logs them in one line. The startup lines also say whether the
  app runs as a bundle and which certificate file OpenSSL uses. An unexpected
  error in a desktop app worker now writes its traceback to the log. (#878)
- Draft Omen tells you when Arena's Detailed Logs are turned off. Arena still
  writes `Player.log` without them, so before this change the app waited for a
  draft that never showed up. It now reads the header Arena writes at startup,
  shows a dialog with the steps to enable Detailed Logs (Plugin Support) and
  restart Arena, and keeps the same guidance in the main window. The dialog
  and the guidance clear once Arena restarts with the setting on.
- The live draft view keeps the card list beside the card details and pool
  panels when the window is short, as on a 14-inch laptop. The card list
  scrolls, the pool panel shrinks and scrolls, and the view only switches to
  the stacked layout when the window is too narrow.
- Quick Draft uses the PremierDraft ratings when a set has no QuickDraft
  profile yet, as Traditional and Pick-Two already do. Arena opens Quick Draft
  weeks after a set releases, so Quick Drafts and Moxgate drafts of a new set
  such as FRA showed neutral scores for every card. The ratings read
  `Premier*` until a QuickDraft profile is published. When no format has a
  profile, the ratings status says none are published yet instead of saying
  the refresh failed. (#871)
- Moxgate drafts no longer need a Scryfall bulk file. Draft Omen matches each
  card by the Scryfall id in its hosted card data, or by name for other
  printings, so sets such as FRA that Scryfall has no Arena ids for work on
  release day. (#868)
- When Draft Omen rejects a Moxgate snapshot, for example because a card is
  unknown, the desktop app shows the reason under the Moxgate status and the
  TUI shows it in the status line. The status stays on waiting until a
  snapshot is accepted, and the next accepted snapshot clears the error.
  (#869)
- The app loads hosted card data files that contain fields it does not
  know, so future card data can add fields without breaking this version.
  Required fields are still checked, and `export-set-data` still rewrites
  any file that is not exactly in the current format. Versions 0.6.0 and
  earlier still reject unknown fields. (#867)

## [0.6.0] - 2026-10-02

- `scripts/patch_scryfall_arena_ids.py` adds Arena ids from 17Lands card
  ratings to Scryfall default-cards data. Use its output with
  `export-set-data --bulk-file` for a set Scryfall has no Arena ids for.
  `docs/set-profiles.md` describes the steps. (#861)
- The daily profile refresh uses the committed card data for a set when
  Scryfall has no Arena ids for it, so sets such as FRA no longer fail with
  card-metadata-unavailable. The refresh summary lists the sets that used it.
- Draft Omen keeps following a human draft after Arena restarts in the
  middle of it. The parser picks the draft up from the in-progress course in
  the EventGetCoursesV2 course list, so the packs after the restart show up.
  Arena does not log the picks made before the restart. When Draft Omen saved
  them before the restart, recommendations and the pool still use them, and
  the full pool from DraftCompleteDraft fills any gap at the end. (#856)
- `watch` and `replay` no longer fail in the middle of a human draft when
  Arena answers a failed pick with the table state. The parser drops the
  failed pick and records the card from the resubmitted request. Other
  unknown pick response bodies are ignored. (#855)
- Before the first draft arrives, `draftomen-tui watch --source moxgate` says
  it is waiting for the Moxgate extension to send a draft instead of waiting
  for Arena. (#851)
- The desktop app no longer has a Mocked Draft button in the header. Mocked
  Draft is now an option in the draft source selector next to Arena and
  Moxgate, and choosing it opens the Mocked Draft dialog. With Moxgate
  selected, the account shows as `moxgate` and cannot be changed. (#850)
- The TUI Moxgate snapshot test waits for the receiving phase as well as the
  rendered pack. The pack can render before the phase changes, which failed
  at random on a busy CI runner.
- `draftomen-tui watch --source moxgate` shows Moxgate drafts in the TUI.
  `--plain` is no longer required. Quitting the TUI stops the receiver and
  frees the port. (#833)
- The TUI account-cycling tests wait for the ChooseAccount worker to finish
  after pressing "a" instead of pausing once, which failed at random on a
  busy CI runner.
- The desktop app has a draft source selector next to Settings. Choosing
  Moxgate starts the receiver on 127.0.0.1:47326 and shows whether it is
  loading card data, waiting for the extension or receiving a draft. Choosing
  Arena stops the receiver and frees the port. A port already in use shows an
  error naming the port. Card data comes from the Mocked Draft Scryfall bulk
  file set in Settings or passed with `--scryfall-bulk-file`. (#829)
- `draftomen-tui watch --source moxgate --plain` saves Moxgate drafts under the
  fixed account id `moxgate` and prints a deck build sheet after "Draft
  complete". Moxgate snapshots carry no account id, so these drafts were not
  saved before. (#839)
- The Qt adapter startup coalescing test waits for the post-start state to
  arrive instead of reading the observed states as soon as the session is
  ready, which failed at random in the parallel CI `gui` job. The `gui` nox
  session now runs the Qt test files one at a time, because several of them
  failed at random with parallel workers on the 4-core CI runner. Other tests
  still run in parallel.
- A Chrome extension in `extensions/moxgate` reads the Moxgate draft page and
  posts each pack and pool to `draftomen-tui watch --source moxgate --plain` on
  127.0.0.1. Load it unpacked from chrome://extensions. Its popup shows whether
  Draft Omen is running and what happened to the last snapshot. A new `extension`
  CI job runs its tests. (#828)
- `draftomen watch --source moxgate --plain` starts the Moxgate receiver
  instead of following Player.log and shows recommendations for each pack the
  browser extension posts. `--moxgate-port` overrides the default port 47326.
  Card data for all sets comes from one local Scryfall bulk file, `--bulk-file`
  or the Mocked Draft download in the app dir, and watch fails at startup when
  that file is missing. The Moxgate source needs `--plain` for now. (#832)
- Tests run in parallel with pytest-xdist by default. The full suite takes
  about a quarter of the time it took before on a 10-core machine. Pass `-n 0`
  to run tests one at a time. The Moxgate receiver also checks for shutdown
  every 0.05 seconds instead of 0.5, so stopping it is faster. The CI `tests`
  job no longer runs the Qt test files, which the `gui` job already runs, and
  a Qt adapter test now waits for each published state before reading it.
- Add a loopback receiver for Moxgate snapshots. It listens only on a loopback
  address, accepts `POST /moxgate/snapshot` from `chrome-extension://` origins
  that send the `X-Draftomen-Moxgate` header, caps the body at 256 KiB and
  answers a malformed snapshot with 400. Accepted snapshots go on a queue that
  the session thread turns into draft events. Nothing starts the receiver yet.
  (#831)
- Add a Moxgate snapshot adapter that turns successive draft page snapshots
  into the existing draft events. It derives each pick and its pack and pick
  coordinates from the change between snapshots, and rejects out-of-order,
  skipped or unresolvable snapshots with an error. (#826)
- The website has a News page that shows the release notes of each version,
  taken from this changelog. Releases now write the page with
  `scripts/write_release_news.py`, and the release check fails if it is missing.

## [0.5.0] - 2026-10-01

- Player-facing text now calls set profiles "ratings". The desktop status
  banner and Settings, the TUI, plain watch and the README use the new word.
  Code, URLs, manifest keys, cache paths and CLI commands keep "profile".
  (#820)
- Add Reality Fracture (FRA) card data and early Premier, Traditional and
  Pick-Two profiles. Scryfall has no Arena ids for FRA yet, so this one-time
  export takes the 280 FRA Arena ids from 17Lands ratings and matches them to
  Scryfall prints by name. The 10 Special Guests cards are left out, as in
  other sets, and so are basic lands, because 17Lands does not rate them. The
  daily refresh keeps this file until it is invalid, so a later re-export
  with Scryfall's own ids is a manual step.
- The README, PRD, website and Store listing now describe Quick, Premier,
  Traditional and Pick-Two drafts instead of Quick Draft only. The README has a
  format table and names the limits of human drafts, including that Traditional
  drafting has no real Arena log sample yet. The log-format document covers
  format detection from event metadata, the 1-based human-draft coordinates,
  picks with one or two cards and the `UTC_Log` thread prefix. Pick scoring and
  audit documents explain the ratings fallback table and how a Pick-Two pick
  counts against the recommendation. The package, Windows app and
  `draftomen-tui --help` descriptions now read "draft assistant". A new rule
  in `AGENTS.md` and the README forbids committing or publishing raw Arena
  logs, anonymised third-party samples or player-identifying data. (#264)
- A human draft whose log skips a pick submission now saves Arena's full
  `CardPool` from `DraftCompleteDraft` as its pool, so a Pick-Two draft with
  one missing request keeps all 42 cards instead of 40. The missing pick stays
  empty. The pool updates when the `CardPool` arrives after the draft already
  completed, and replay and plain watch print a second "Draft complete" line
  that counts the added cards. A `CardPool` that lacks a recorded card leaves
  the saved pool unchanged and logs a warning. (#800)
- Mocked Draft can run a Pick-Two draft with a 4-seat pod and two cards per
  pick, chosen separately from Manual and Auto. The Mocked Draft dialog has a
  Format selector, and a manual Pick-Two pick stages the first card before
  the second press submits both. Quick Draft keeps its 8-seat
  pod and one card per pick. The `test-draft` command takes `--format quick`
  or `--format pick_two`, and a Pick-Two trace line lists both cards. Premier
  and Traditional are not offered, because bots would only relabel a Quick
  Draft. (#658)
- Premier, Traditional and Pick-Two drafts are supported end to end, checked
  on real Arena logs in plain watch, the TUI and the desktop app. The parser
  now reads the "Entering table draft queue" scene line, for example
  `MSH_Premier_Draft` or `HOB_PickTwo_Draft`, as the draft event when a log
  has no `EventJoin` line. An `EventJoin` for the same set and format keeps
  its dated event name. `scripts/verify_real_logs.py` prints the format,
  packs, logical picks, cards, gaps and completion of each local private log
  without card IDs or UUIDs. (#779)
- Add hand-written synthetic fixtures for a complete Premier, Traditional and
  Pick-Two draft, each running from ingestion to plain watch and replay
  output. Pick-Two ends with 21 logical picks and 42 cards, the one-card
  formats with 42 picks and 42 cards. Tests derive the variants from these
  fixtures: thread prefix, missing first notify, missing submission, failed
  pick response, repeated notify, truncated last line, and completion with
  and without `DraftCompleteDraft`. (#778)
- The desktop live view names the detected draft format and shows pack and
  pick progress from the draft rules, for example "Pack 1 of 3 · Pick 4 of 7 ·
  take 2 cards" in Pick-Two. The recent picks gallery lists every card of a
  logical pick. The pre-draft view and the waiting status no longer mention
  Quick Draft: they read "Ready for your next draft" and "Waiting for a
  draft.", and name the format once it is known. (#777)
- The desktop GUI adapter state gains a `draft_progress` block with the draft
  format name, pack and pick coordinates, and the pack count, picks per pack
  and cards per pick from the active rules. An unknown format publishes a
  neutral block with every value empty. The pool gains
  `recent_logical_picks`, which groups recent picks by logical pick so a
  Pick-Two pick lists both cards. Existing state keys are unchanged. (#776)
- The TUI names the detected draft format in the waiting title, the detected
  title, and the status bar, and opens with a neutral "Waiting for a draft"
  state. The pack title shows progress from the draft rules, for example "Pack
  1 of 3, Pick 4 of 7, take 2 cards" in Pick-Two. The pool summary shows the
  last pick with every card, and Pick-Two pool counts read "8 cards from 4
  picks". Quick Draft counts stay unchanged. (#775)
- `watch --plain` names the draft format in each pick status line and shows
  pack and pick progress from the draft rules, for example "Pack 1 of 3, Pick
  4 of 7, take 2 cards" in Pick-Two. A Pick-Two pick prints both cards on one
  "Chosen cards" line. Watch opens with a neutral "Waiting for a draft." line,
  and a Quick Draft start adds a format summary line. (#774)
- Backtest uses the draft rules for logical pick counts and scores Pick-Two
  selections against the top recommendation. Reports show both selected cards,
  and scoring keeps the saved pool before each pick. Quick Draft output stays
  unchanged. (#773)
- Replay names the draft format and uses its rules for pick counts. Pick-Two
  selections keep both cards at one coordinate. Audit records include the
  format and count how many of the top two cards in the active ranking were
  selected. Quick replay intentionally gains a format header. (#772)
- Live draft progress and pool ledger totals follow the active draft rules.
  Pick-Two records 21 logical picks and 42 cards, and pending recovery keeps
  its format, coordinates and selected cards. Mocked Draft keeps its 13 or 15
  picks per pack. (#771)
- Live Premier, Traditional and Pick-Two drafts load card data on the first
  offered pack, so recommendations and `watch --plain` scored rows appear
  without a restart. The load permits networking as Quick Draft detection
  does, then later packs and retries use local data only. (#801)
- The live session now loads set profiles and ratings for the detected draft
  format instead of always asking for QuickDraft. Quick uses `QuickDraft`,
  Premier uses `PremierDraft`, Traditional tries `TradDraft` then
  `PremierDraft`, and Pick-Two tries `PickTwoDraft` then `PremierDraft`. The
  local cache and the hosted refresh both follow that order, and an exact
  profile replaces a fallback one when it appears. Snapshots expose the
  detected format, and the contextual evidence status reports a fallback.
  Rating labels name the format that supplied the rating, such as `Trad`, and
  add `*` to a fallback, such as `Premier*`, so Quick Draft cards now read
  `Quick` instead of `Profile`. An augmented model is used only when it was
  trained on the draft's own format or on PremierDraft; otherwise Augmented
  Intelligence reports it as unavailable for that format. (#770)
- The log parser now reads human-draft picks and completion for Premier,
  Traditional and Pick-Two drafts. Each successful `EventPlayerDraftMakePick`
  request becomes one pick with 0-based pack and pick numbers, holding one card
  or two for Pick-Two. A rejected pick is dropped, and a repeated request or
  response counts once. A pick with no logged response is still recorded. The
  draft completes once, from the last pick response or from `DraftCompleteDraft`,
  with the picks the parser recorded. A missing pick stays a gap. The card pool
  Arena reports is only compared with those picks, and a mismatch writes a
  warning to the log. Human-draft packs now carry the pool picked so far, so
  the pool store accepts them. Malformed or unknown human-draft lines are
  ignored. (#259)
- Live Draft keeps the two-column layout on laptop screens such as 1352x799.
  The card details column shrinks from 550 px to 350 px before the view
  switches to stacked tabs, and the card preview gives up height before the
  pool summary, so the whole mana curve stays visible. Windows narrower than
  about 1240 px or shorter than about 770 px still use stacked tabs. (#242)
- Errors the live session shows, such as a failed ratings or card data
  download, a failed deck build or a failed backtest, are now written to
  `~/.draftomen/logs/draftomen.log` with their code, id and message. Each error
  is logged once when it first appears. Recoverable errors log at WARNING and
  others at ERROR. (#796)
- Settings has a Troubleshooting card with an "Open logs folder" button. It
  creates `~/.draftomen/logs` if it is missing and opens it in the file
  manager. If the folder cannot be opened, Settings shows the folder path in
  an error message. The README now has a Troubleshooting section that lists
  the files to attach to a bug report and where they live on macOS and
  Windows. (#792)
- Draft Omen now writes a rotating application log to
  `~/.draftomen/logs/draftomen.log`. The desktop app and `draftomen-tui` share
  the file. Each run starts with a line holding the app version, the OS and
  the Python version. The log records unhandled exceptions from the main
  thread and worker threads with their tracebacks, Qt warnings, and the errors
  the desktop app also prints to stderr. The file rotates at 1 MB and keeps
  three older files. If the logs folder cannot be created, the app still
  starts and prints the reason to stderr. The log never copies `Player.log`
  lines. (#791)
- The draft audit log now records multi-card picks. `choice_made` records
  store a `selected_grp_ids` list in place of `chosen_grp_id`, and the audit
  schema moves to version 2. `recommendation_followed` is true when the
  recommended card is one of the selected cards. Existing schema 1 logs stay
  readable without being rewritten, and a rescan does not duplicate their
  choices. `docs/draft-audit-log.md` describes the schema 2 record. (#783)
- Windows releases now ship only through the Microsoft Store. Stable GitHub
  Releases and the rolling development prerelease no longer publish the
  unsigned Windows `.exe`, and their checksum files list only the macOS DMGs.
  The Windows job still builds and smoke-tests the executable and the MSIX,
  and uploads both as Actions artifacts for testing and Store submission. The
  README, release guide, desktop bundle guide and release skills now point
  Windows users to the Store listing. `docs/microsoft-store.md` adds a table
  for the manual install and update check on a Windows 11 device. (#330)
- `docs/microsoft-store.md` now explains how to publish each release to the
  Microsoft Store by hand in Partner Center. Store updates stay manual because
  the Store Developer CLI needs a Microsoft Entra tenant, and Microsoft's
  tenant sign-up does not finish without a payment card. (#329)
- The website's Windows button now opens the Microsoft Store listing in place
  of the unsigned `.exe` release asset, and the install note says Windows
  installs come from the Store. The home page shows one button per platform:
  macOS for Apple Silicon and Windows for the Store. The Intel macOS build
  moves to a text link below the buttons. The release output check fails if
  the Windows button points anywhere else or if any page links to a `.exe`.
  (#761)
- Draft Omen 0.4.2 is live in the Microsoft Store:
  https://apps.microsoft.com/detail/9NPCD3VLZQMX. `docs/microsoft-store.md`
  records the published package, its checksum and the certification history.
  (#328)
- Draft state files now store each pick's cards as a `selected_grp_ids` list,
  so a Pick-Two pick keeps both cards at one pack/pick coordinate and adds both
  to the pool once. The state schema moves to version 2. Version 1 files load
  through a migration and are saved as version 2 on the next change. Replaying
  the same pick is a no-op, and a different selection at the same coordinate
  raises the existing conflict error. `DraftState` gains `selected_card_count`
  beside the logical `chosen_pick_count`. Backtest reports skip multi-card
  picks with the reason `multi-card pick`. Quick Draft output is unchanged.
  (#769)

- `PickMadeEvent` now carries `selected_grp_ids`, a non-empty tuple of Arena
  grpIds, in place of `chosen_grp_id`, so one event can describe a Pick-Two
  pick. The Quick Draft parser and the Mocked Draft adapter emit a one-card
  tuple. The pool state still stores one card per pick and raises an error for
  a pick with more cards. Quick Draft replay, audit and backtest output is
  unchanged. (#768)

- The log parser now reads human drafts. A new `draftomen/draft_format.py`
  defines the pack rules for Quick, Premier, Traditional and Pick-Two drafts and
  maps the `QuickDraft_`, `PremierDraft_`, `TradDraft_`, `PickTwoDraft_` and
  `PickTwoTradDraft_` event prefixes to them, longest prefix first. `Draft.Notify`
  lines become pack-offered events with 0-based coordinates, and a notify that
  Arena logs twice yields one event. A draft that starts at pack 1 pick 2 works.
  Unknown event prefixes and malformed notify lines are ignored. Lines that
  start with a `[<thread>] ` prefix, as in Arena's rotated `UTC_Log` files,
  parse like the plain lines. Quick and Mocked Draft parsing is unchanged. (#261)

- Ruff now lints Python code with the `F`, `E4`, `E7` and `E9` rules. A
  pre-commit hook runs `ruff check` on staged files, and the nox `ci` session
  runs it on the whole repository. The 36 existing findings are fixed. Three
  tests that had lost their final assertions check their results again. (#750)

- `draftomen-tui build-augmented-set` now reports progress while it checks the
  rows of the draft and game dumps. It prints a line at most every 10% of the
  file read or every 5 seconds, with the rows checked so far, and a final line
  with the total rows. A dump reused from the input cache shows the same
  lines. (#753)
- Manual native bundle builds now keep Nuitka's cache between runs, keyed by
  runner OS, architecture, Python version, Nuitka version and `uv.lock`. The
  macOS jobs install `ccache`, and the Windows job uses Nuitka's `clcache`.
  Tag release builds skip the cache and always compile from scratch. (#736)
- The MSIX package now holds a Nuitka standalone build, with `DraftOmen.exe`
  next to its DLLs, instead of the onefile executable. Antivirus engines,
  including the Microsoft Store malware scan, flagged the onefile build.
  (#764)

## [0.4.2] - 2026-09-27

- Add `docs/microsoft-store.md` with what the first Microsoft Store
  submission needs: the Store listing text, runFullTrust justification,
  certification notes, age rating guidance and a publication record to fill
  in. Add Store screenshots rendered from a recorded MSH Quick Draft, two of
  them without card art. (#328)
- The Windows CI job now builds the MSIX with MakeAppx and zips it into a
  `.msixupload`. It installs a test-signed copy, runs the mock smoke test from
  the installed package, and removes the package. It then uploads the
  `.msixupload` and the SHA-256 of the `.msix` inside it as a CI artifact.
  (#756)
- Add the Microsoft Store MSIX package definition for the Windows app: a
  manifest with the Partner Center identity, the Store logos, and
  `scripts/msix_package.py`, which stages the package folder, maps `X.Y.Z` to
  `X.Y.Z.0`, and rejects a release version that does not increase. (#755)
- WOE now has a published augmented model with a Card Pairs table. On held-out
  PremierDraft picks, Pool Shape raises top-1 from 0.4912 to 0.5398 and MRR
  from 0.6692 to 0.7110 over Basic DO. The Card Pairs test passed with a
  held-out gap of +3.88 pp [+3.56, +4.26]. At the selected weight of 0.25,
  pairs raise top-1 to 0.5424 and MRR to 0.7127.
- When the Card Pairs correction moves a card up the ranking, the GUI card
  preview and the TUI focused card details show `Pairs well with <card>`. The
  named card is the pool card with the largest pair score. Cards that pairs did
  not move up show no line. (#745)
- The TUI can now use Augmented Intelligence. The configuration opened with
  `c` has an Augmented Intelligence switch, off by default and saved in
  `tui-preferences.json`. When it is on, the TUI loads the set's model, from the
  cache or the published manifest, and DO scores include its adjustment. (#745)
- Pick scores now use the Card Pairs table to break close calls. Each offered
  card gets the sum of its pair scores against the current pool, centered on
  the pack average, times a weight, and clipped to ±8 points. The Card Pairs
  and Pool Shape corrections together stay within ±8 points. The build picks
  the weight with the best validation MRR, then top-1, where weight zero is
  Pool Shape alone. It stores the weight in the table and prints it with
  held-out top-1 and MRR with and without pairs. An artifact without a table, or with a table that
  has no weight, scores as before. (#744)
- `build-augmented-set` now also downloads the set's 17Lands game dump
  through the checksummed draft dump cache. It builds a Card Pairs table from
  games drafted before Model C's validation period and tests it on the later
  games. The table is published under the artifact's `training` field only
  when decks with better pairs win more games than decks of equal card
  strength in the same colours and player rank, with a 95% lower bound above
  zero. A failed test publishes the model without a table. The build prints
  the gap, its range and the result. Released clients still load the
  artifact, because they accept any object under `training`. (#743)
- `build-augmented-set` now matches pool columns to pack columns by card name,
  so dumps such as WOE that list them in a different order load. It still
  fails when the two column sets name different cards. (#741)
- Add `scripts/compare_augmented_candidates.py`, an offline spike that ranks
  held-out picks with three candidate models next to Basic DO and Pool Shape,
  the name now used for Model C. Card Pairs scores cards by how often they win
  together in 17Lands game data. Player Picks learns the card players take
  from the exact pack and pool, and Winner Picks does the same from 7-win
  drafts only. The script uses Model C's chronological split and reports
  top-1 and mean reciprocal rank with bootstrap ranges, a view limited to
  7-win drafts, and the rank-adjusted win-rate gap of drafts that followed
  each candidate. Its `--games-only` mode tests the pair signal on held-out
  17Lands games: whether decks with better pairs win more than decks of equal
  card strength in the same colours and player rank. It reorders pool columns
  for dumps such as WOE that list them in a different order. No app code
  changes. (#717)
- Show 17Lands card-rating counts in the Profile Refresh summary. Each
  successful set and format pair lists the fetched rows, the rows accepted
  into the profile, and the rejected rows grouped by reason. It also says
  whether those counts add up and how many profile ratings came from other
  formats. The static card-data counts are now labelled as set artifacts.
  (#402)
- Update the release skill for signed macOS releases: the new asset names, the
  run time, and a check that a downloaded DMG is notarized and stapled.
- Fix a segfault when the live adapter shuts down while its worker thread is
  finishing. `shutdown()` now queues the stop through an adapter signal
  instead of calling the worker, which the thread may be deleting. (#727)

## [0.4.1] - 2026-09-26

- Publish the signed macOS DMGs as `draftomen-vX.Y.Z-macos-arm64.dmg` and
  `draftomen-vX.Y.Z-macos-x86_64.dmg`, and the checksum file as
  `draftomen-vX.Y.Z-sha256sums.txt`. The Windows executable keeps its
  `unsigned` name. The website download buttons, the README and the release
  docs use the new names. The README covers installing, Gatekeeper and
  notarization troubleshooting, and uninstalling, and `docs/releasing.md`
  adds a post-release check that opens a browser-downloaded DMG on a Mac that
  has never run Draft Omen. (#730)
- Sign, notarize and staple the macOS DMGs in tag releases. `release.yml`
  calls `native-bundles.yml` with `sign_macos: true`, and only the macOS jobs
  of that call use the `macos-release` environment. Each job builds with
  Nuitka's Developer ID signing, copies the verified app to `Draft Omen.app`
  with `ditto` so the data-file signatures survive, signs and notarizes the
  DMG, and runs the smoke test on the app inside the stapled DMG. An
  always-run step deletes the temporary keychain and credential files.
  The mounted smoke test now retries a busy `hdiutil detach` before forcing
  it. Development builds stay unsigned. The release asset names still say
  `unsigned` until #730 renames them. (#729)
- Document the macOS signing credentials in `docs/releasing.md`: the
  Developer ID Application certificate, the App Store Connect Team API key,
  the protected `macos-release` environment that only `v*` tags can use, the
  secret and variable names, and how to rotate or revoke each credential.
  (#728)
- Stop publishing Draft Omen to PyPI and Homebrew. A tagged release now only
  builds the native macOS and Windows bundles and attaches them to the GitHub
  Release. The release workflow drops the wheel build, the wheel smoke tests,
  the PyPI publish job, and the Homebrew job. `homebrew.yml`, the formula
  template, `scripts/render_homebrew_formula.py`, and `tests/package_smoke.py`
  are removed. Version 0.4.0 stays on PyPI and in the Homebrew tap but gets no
  further updates. The README now points to the GitHub Release downloads.
- Fix the Homebrew formula build. `bidict`, a dependency of
  `python-socketio`, builds with `uv_build`, which Homebrew compiles from
  source with Rust. The formula now declares `rust` as a build dependency.

## [0.4.0] - 2026-09-25

- Publish an Intel macOS DMG next to the Apple Silicon one. A second macOS
  build job runs on the `macos-15-intel` runner, and each macOS job fails when
  `lipo -archs` reports the wrong architecture for the app executable. The
  macOS release assets are now named `unsigned-macos-arm64.dmg` and
  `unsigned-macos-x86_64.dmg`, the checksum file lists both, and the website
  offers both downloads. (#347)
- Fix the Windows native build, which had two separate faults:
  - Since #332 it failed its bundled-profile check. A Windows checkout
    converted line endings in the HOB profile snapshot and the bundled
    baseline profile, so their bytes no longer matched the recorded sizes and
    SHA-256. A new `.gitattributes` turns off line-ending conversion for
    `profile-snapshots/` and `draftomen/baseline_profiles/`.
  - Since #555 the built executable failed to start because the
    `pyside6-deploy` specs excluded `QtTest`, which removed `Qt6Test.dll`
    while `qt_gui.py` imports `PySide6.QtTest`. The specs no longer exclude it.
- Add a Sets page to the website at `/sets/`, linked from the navigation. It
  lists the supported sets, those with card data and 17Lands ratings, and
  marks the ones with an augmented model. A second list shows the sets that
  have no 17Lands ratings yet. (#707)
- Load per-set card data in the CLI `replay`, `build`, `backtest`,
  `benchmark-picks` and `refresh-structure-targets` commands, the same data
  the desktop app uses. They no longer read `~/.draftomen/carddb.json`, and
  ratings metadata recovery no longer writes it. `--bulk-file` still
  replaces the card data for fixtures and CI. `refresh-data` now only prints
  that card data downloads per set, and an existing `carddb.json` can be
  deleted. (#706)
- Keep pipeline caches out of the user data directory. `build-augmented-set`
  now caches draft dumps in `.draftomen/corpus-cache/profile-input-cache`, and
  `refresh-profile-data` caches 17Lands ratings in
  `.draftomen/corpus-cache/17lands`, both relative to the working directory.
  Both commands take `--cache-dir` to use another root, and
  `refresh-profile-data` no longer accepts the hidden `--app-dir` option.
  Nothing writes `~/.draftomen/profile-input-cache` or
  `~/.draftomen/set-enrichment` any more, so both can be deleted.
  `~/.draftomen/17lands` stays for the CLI `build`, `replay` and `backtest`
  ratings. (#705)
- Check downloaded card data against the sets manifest. With network access,
  the card-data client reads `sets/manifest.json` once per client, rejects a
  download whose SHA-256 differs from the manifest, and downloads again when a
  cached file no longer matches it. A failed update keeps the valid cached
  file, and an unreachable manifest leaves cached sets in use. (#704)
- Publish `sets/manifest.json` on the website. It lists every set with card
  data, and gives each set's name, card-data URL, size and SHA-256, profile
  formats with their maturity, and augmented model metrics. `export-set-data`,
  `build-augmented-set` and the Profile Refresh publication regenerate it.
  (#703)
- Make `build-augmented-set` report its progress. It prints one line as each
  stage starts, the dump download at most every 10% and 5 seconds, and how
  many picks training and evaluation use. Basic DO scoring now reports in 25%
  steps instead of once per 5,000 picks. (#710)
- Publish the DFT PremierDraft augmented model. On 889,392 held-out picks it
  raises Basic DO top-1 from 0.520 to 0.562 and mean reciprocal rank from
  0.690 to 0.726.
- Make `build-augmented-set` train against the set profile the website
  publishes in `website/public/profiles`, with its checksums verified. It used
  to read only the local app cache and fall back to a generic profile without
  ratings, which calibrated DFT against the wrong baseline and reported it
  only after training. The build now stops before any download when the set
  has no published profile with ratings, and stops before training when the
  dump's format has none.
- Let `build-augmented-set` train on draft dumps with bonus-sheet cards that
  the set card data does not list, such as the 10 DFT Special Guests. Their
  metadata comes from the local Scryfall bulk file, preferring an Arena
  printing, and the set's own printing wins when both exist. (#715)
- Raise the profile input cache limits to 300 MiB per entry and 1 GiB in
  total. The DFT PremierDraft public draft dump is 205 MB, so the old 128 MiB
  limit rejected it and `build-augmented-set DFT` trained on the much smaller
  TradDraft dump instead.
- Let `build-augmented-set` read 17Lands draft dumps that have no `pick_2`
  column. 17Lands added that column for Pick Two Draft, so older dumps such
  as DFT failed with "Draft dump is missing required columns: ['pick_2']".
  Without the column, no row counts as a second pick.
- Make the weekly historical profile refresh process at most 6 set and format
  pairs per run, keeping each set whole, and skip pairs that already have a
  published profile. The old run refreshed all 128 historical pairs at once,
  17Lands stopped answering after about 105 requests, and the run published
  nothing. A
  historical pair with no 17Lands games, such as IKO TradDraft, is now listed
  as skipped and no longer fails the run. (#709)
- Close the Mocked Draft dialog once the draft started from it is under way,
  so the live drafting view is visible. A failed start keeps the dialog open
  with its error, and reopening the dialog during a draft to leave it keeps it
  open.
- Let Mocked Draft offer booster cards that the set card data does not list,
  such as SPG, MUL, BIG, and OTP bonus-sheet cards and 32 KTK cards. A card
  maps to another Arena printing of the same card when the set has none, and
  its metadata comes from the local Scryfall bulk file, or from the card
  fields Draftmancer sends when the printing never reached Arena. These cards
  carry no ratings and score the neutral prior. (#696, #697)
- Make the GUI replay smoke check wait for a pending hosted profile refresh
  before it captures. A fast replay finished before the MSH profile download,
  so the check showed fallback ratings even though the session adopts the
  profile once it arrives. (#683)
- Let Mocked Draft play Draftmancer packs that are not 14 cards. Pack events
  carry the pack size, and the pick stage, remaining picks, and pool ledger use
  it, so 15-card sets such as LCI and 13-card sets such as BLB draft all 45 or
  39 picks and reach a deck build. Arena drafts keep 14-card packs. (#695,
  #682)
- Fix Mocked Draft booster cards that failed to map to an Arena card. The
  Scryfall mapping now reads every set in the bulk file, uses the first face's
  oracle id when the card has none, and picks the lowest Arena id when a card
  has several Arena printings, such as the LCI Travel Poster basics. This fixes
  booster decoding for LCI, M21, and SNC and startup for TDM and ECL. Booster
  errors now name the card by name, set, and collector number. (#682)
- Add a QML regression test showing that the Mocked Draft set selector keeps
  the chosen set, such as LCI, through state updates and after Start, and that
  Start sends that set. The fix shipped with the set picker in #688. (#681)
- Make "Refresh hosted ratings" work during a Mocked Draft. The refresh now
  uses the simulated set's profile client and updates only the Mocked Draft
  session, so the Arena profile is never touched. If no hosted profile exists,
  the ratings banner says so, and fallback scores stay active. (#687)
- Remove the "DO recommendation" comparison sentence and the repeated
  "Pack 1, pick 6." status line from the desktop Live Draft header in wide
  and narrow layouts. The pack heading, ranked cards, and controls stay. (#655)
- Remove the narrative score paragraph from the desktop Live Draft card
  details in wide and compact layouts. The card image and the structured
  score, win rate, grade, ALSA, and fit fields stay. (#654)
- List every Draftmancer-supported set in the Mocked Draft picker by full name
  and code, such as "The Hobbit (HOB)", in alphabetical name order. A set
  without cached card data shows a "Download set card data" button, and Start
  stays disabled until a validated download completes. A failed download shows
  the set and the reason, and Start stays disabled. (#657)
- Label the desktop card-detail score "Augmented DO Score" when a validated
  per-set model adjusted it, in both wide and narrow layouts and in the
  accessible description. Scores keep the plain "DO Score" label when the
  switch is off or the set has no model. (#656)
- Remove the unused role-profile compile, load, dump, and rebuild helpers and
  the `CompiledRoleProfile` type. `resolve_card_roles` and
  `RoleClassifier.resolve` no longer take a `profile` argument and always use
  the local classifier with reviewed overrides. (#680)
- Republish the HOB and DFT profiles as clean schema-4 profiles and remove the
  unused `enrichment-publications.json` record. Retrain the HOB augmented model
  against the clean Basic DO baseline. It passes both held-out gates on 274,932
  picks: top-1 rises from 0.5489 to 0.5922 and mean reciprocal rank from 0.7115
  to 0.7474. (#664)
- Remove the `enrich-set` and `list-enrichment` commands, the offline
  semantic-enrichment extraction, review, and projection code, and its
  OpenRouter and guide clients. Profile publication and refresh no longer
  retain enriched manifest entries or report enrichment conflicts. Card-data
  export and ratings-based profile generation are unchanged. (#662)
- Remove typed relationship scoring, pool-ledger support, and advice. Keep
  empirical SetProfile scoring, local card-role classification, generic synergy,
  and existing audit and draft-history readers. (#673)
- Generate clean schema-4 SetProfiles. Ignore retired semantic fields when
  reading schemas 1–3 and reject them in schema 4. Keep confirmed enrichment
  artifacts standalone, treat old `semantic-only` manifests as history, and
  preserve the independent augmented artifact path. (#663)
- Retire relationship availability, advice, and preference state from shared
  and mocked sessions, test-draft APIs, and CLI output. Keep Basic DO scoring
  and contextual evidence. (#672)
- Remove retired relationship controls and advice from desktop Settings, status,
  recommendations, and card detail. Keep contextual scoring, Augmented
  Intelligence, and Mocked Draft. (#674)
- Remove the retired AI-enhanced-suggestions preference from the Qt adapter
  and desktop Test Draft factory. Keep the shared session command and
  non-desktop runtime option. (#675)
- Stop emitting legacy relationship fields in audit and backtest output while
  preserving reads of existing audit and draft-history records. (#669)
- Remove legacy AI-enhancement controls and status from Textual and plain
  watch while preserving ordinary recommendations. (#671)
- Preserve source-supplied ALSA in generated HOB profiles so recommendation
  rows and selected-card details can show it. Keep missing values unavailable.
  (#653)
- Remove rating attribution from shared recommendation comparisons while
  keeping other selected factor explanations intact. (#652)
- Keep the desktop Augmented Intelligence choice on across restarts and
  Mocked Draft source changes, even when the current set has no model.
  Unavailable or failed models leave Basic DO and manual picks working. (#651)
- Load the published HOB augmented model when a desktop Mocked Draft starts.
  Keep model loading off the session thread, and enable the setting for
  simulated HOB offers without requiring another action. (#624)
- Publish the first HOB PremierDraft augmented model after it beats Basic DO
  on held-out Top-1 agreement and mean reciprocal rank. Its manifest records
  the source and points to the compressed model by checksum. (#624)
- Publish one validated augmented model with `build-augmented-set SET` only
  when both held-out metrics beat Basic DO. Canonicalize public dump URL format
  casing, read compressed cache objects by gzip signature, keep draft dumps in
  the private cache, and update the manifest after installing the object.
  (#639)
- Train one explicit set from pinned draft data and return a validated runtime
  artifact only when held-out Top-1 and MRR both beat Basic DO. Keep the HOB
  pilot command and reject mismatched set, card, profile, and source data. (#644)
- Package the HOB compact trainer for import without changing its pilot command
  or strict held-out gate. Add a deterministic passing compact regression. (#643)
- Reuse valid published per-set card data without fetching sources or changing
  its bytes. Generate only a missing requested set and reject invalid existing
  files or unsupported set codes without replacing artifacts. (#637)
- Select a listed public 17Lands Draft Data dump for one set, preferring
  PremierDraft before TradDraft and QuickDraft. Reuse validated cached bytes
  and keep the source URL, checksum, retrieval time, and license for later
  augmented training. (#636)
- Explain the augmented DO arithmetic in the desktop card detail. The
  selected-card detail shows Basic DO, the signed adjustment, and the total
  DO Score when augmentation is on, and keeps the plain DO presentation
  otherwise. (#633)
- Show Augmented Intelligence availability and control in the desktop. Settings
  gains a persisted Augmented Intelligence switch that stays off and disabled
  until the active set has a validated model, the live status strip reports
  unavailable, available, or on, and the adapter owns the per-set model load
  off the session thread, failing closed to Basic DO. (#632)
- Apply the validated per-set augmentation delta to live scoring behind one
  default-off session flag. Live totals clamp the bounded artifact adjustment
  onto Basic DO and order on the float total, fail closed to Basic DO when no
  model is usable, and expose per-set availability plus an adapter-owned load
  request with per-row basic and adjustment scores. (#621)

- Add the per-set augmentation artifact contract, set-keyed manifest, and
  offline-first runtime client with content-addressed downloads, atomic caching,
  and framework-free bounded inference. (#620)

- Train the HOB coarse-context Model C with fixed-seed parameters, bounded
  additive calibration, and held-out Basic DO comparisons. Write a local model
  artifact only when both Top-1 agreement and mean reciprocal rank improve.
  (#619)

- Prepare reusable per-set training rows from pinned public draft data with the
  tested 22 pool-summary values, whole-draft chronological splits, source
  provenance, Oracle card IDs, and leakage-safe reports. Resolve full card and
  face names through set metadata so HOB remains the first checked set without
  hard-coding it in the loader. (#618)

- Disable legacy AI-enhanced relationship scoring in production recommendations,
  backtests, live sessions, and the desktop settings control while retaining the
  schema-3 data and explicit offline calibration path. (#617)

- Separate drafted-card relationship advice from ordinary scoring rationale and remove
  confidence and mana-production filler from focused card explanations. Mark cards that have
  advice, show an explicit per-card no-match result, score either endpoint when its partner is
  drafted, preserve all Oracle-derived capability roles in the published profile, and use
  validated draw, exact shared-subtype, Landfall, Ferocious, and Storied evidence in live advice.
  Restrict token-maker classification to creature tokens so Treasure creation cannot produce false
  creature-token synergy claims. (#595)

- Give recovered enrichment publications a current timestamp so normal clients can replace an
  older cached profile instead of rejecting the recovered artifact as stale. (#595)

- Republish the recovered HOB Quick Draft enrichment and expose relationship advice in the
  headless real-Draftmancer pick trace. (#595)

- Show readable drafted-card relationship advice in focused card intel, including useful
  interactions whose effective score increment is zero, and explain the independent contextual
  scoring and AI-enhancement settings in the desktop UI. (#594)
- Score supported and conditional pool relationships within existing synergy bounds, preserve
  zero-effective relationship provenance in audit and backtest output, and avoid generic synergy
  double counting. (#611)
- Classify drafted-pool relationship evidence as supported, conditional, incompatible, or
  unsupported while retaining exact clause, qualification, card, and profile provenance. (#606)
- Recover typed Hone counter sources and Equipment payoffs, including Dwalin-to-Equipment relationships and Sting's qualified self interaction, from saved HOB evidence without provider calls (#607).
- Recover Bilbo's Gambit's complete Gift instruction with its optional opponent promise, Treasure
  object, and qualified spell-lock branch in offline role profiles. (#608)
- Derive qualified source-to-replacement relationships from distinct explicit HOB token creators,
  excluding Army growth, opponent-controlled creation, and duplicate printed instructions. (#612)
- Represent token-creation replacement effects as source-dependent modifiers so they cannot be
  counted as independent token supply during offline relationship conversion. (#610)
- Recover friendly untap effects as typed support instead of disabling removal, including exact
  target, controller, and source-exclusion restrictions in regenerated role profiles. (#609)
- Preserve Adventure component selection and printed exile-then-cast reminders as face-bound
  relationship qualifications while every face shares its parent drafted-card identity. (#592)
- Reconcile saved HOB capability responses during offline resume. The workflow reparses retained
  paid response bytes with the current parser, recovers candidates that older successful results
  silently omitted, preserves stable provenance, and leaves every paid artifact unchanged. (#596)
- Compile source-bound landfall, ferocious, and storied condition maps offline. The
  condition compiler derives helper and payoff capabilities from pinned Oracle text
  with exact-quote evidence, links draft-potential helper edges with thresholds and
  timing preserved, and publishes the map beside reviewed relationships without
  touching finding, run, or confidence math; the offline probe recovers the saved
  #587 family rows through the real `generate-profile` consumer with zero network
  calls. (#591)
- Recover qualified recruit and amass relationships offline. The projection
  compiler binds exact multiline Oracle evidence, retains conditional recruit
  discard, amass mode, Azog controller, and Misty Mountains threshold
  qualifications, recovers qualified payoff participants with source-proven
  cost, choice, timing, and conversion statements, and rejects the four
  subtype-negative pairs as `token_subtype_contradiction`, so all 414 scoped
  HOB findings account through the real `generate-profile` consumer with
  410 qualified rows and four explicit contradictions. (#590)
- Recover qualified relationships through the offline profile pipeline. The
  projection compiler now emits qualified rows: a prerequisite that cannot bind a
  typed clause is retained verbatim as an exact-quote qualification inside the
  participant's own frozen evidence paragraph, so a relationship with one
  untypable statement is projected instead of dropped, and every stored
  relationship gets exactly one deterministic conversion outcome with a
  source-linked reason, one of `decoded`, `qualified`, `missing_evidence`,
  `contradiction`, or `unsupported`, recorded by `generate-profile` in the
  generation report under `relationship_conversions`. The compiler also rejects
  an enabler that consumes a zone its payoff counts, reporting
  `zone_supply_contradiction:<zone>`, unless another capability of the enabler's
  own card face refills that zone from the library or hand. (#589)
- Retain source-bound conditional draft synergies as qualified relationship projections.
  A projection participant may declare the stated cost, choice, condition, mode, party,
  quantity, and timing requirements the clause grammar cannot certify as exact
  `selector`/`occurrence` qualifications inside its own frozen Oracle paragraph;
  declared gaps close `incomplete` verdicts while contradictions still fail, the
  projection reports `decoded` only when nothing is declared and `qualified` otherwise,
  and the optional key keeps legacy artifact and profile bytes unchanged. (#588)
- Document the HOB enrichment coverage audit, source-bound capability and
  relationship ledgers, conditional draft-synergy contract, and offline runtime
  traces. Record missing recovery work without changing production behavior or
  rerunning paid enrichment. (#587)
- Download the Mocked Draft Scryfall bulk source from the dialog. When the resolved
  `scryfall-default-cards.jsonl.gz` is missing the dialog says so and offers **Download
  Scryfall data**, and the click streams Scryfall's `default_cards` bulk JSONL into the
  resolved path through a sibling temporary file with `os.replace`, so progress is
  published as an indeterminate or percentage bar on the existing Mocked Draft state
  channel, a failed or cancelled download never replaces an existing source or installs a
  partial file, the capability re-resolves when the download lands so the dialog is ready
  without a restart, and Start is not gated on the missing file, so it still reports the
  real missing-file error until the download lands.
  (#583)
- Edit and persist the three Mocked Draft sources from the DEVELOPER settings
  section: the Draftmancer checkout directory, the server URL, and the Scryfall
  bulk file each prefill with the effective location, the capability rebuilds on
  the same path as the toggle, and the launch flags stay per-launch overrides.
  (#582)
- Start and stop the pinned Draftmancer server from the Mocked Draft capability.
  `draftomen/draftmancer_server.py` owns the checkout process: it adopts a server
  that already answers the configured location, otherwise starts the pinned checkout
  on a picked loopback port with persistence disabled, waits for a Socket.IO
  handshake, and stops only the process it started on leave, at exit, and after a
  failed start, with every setup failure surfaced as actionable dialog text. (#558)
- Persist Mocked Draft as an off-by-default desktop developer setting with the
  Draftmancer checkout location and server URL. The settings surface exposes it as a
  DEVELOPER toggle that installs or clears the simulated-draft capability live, the
  app-bar action and dialog read "Mocked Draft", `--draftmancer-dir` stays a
  per-launch override, and the in-app path resolves the checkout, card data, and
  Scryfall bulk source from configured or application-data locations instead of the
  process working directory. (#557)
- Serve the confirmed HOB enrichment as a role-bearing profile. Recompiling the
  confirmed artifact `edc7d166…` at the `early` stage publishes
  `objects/75132bf4…json.gz` (schema 3, `enhancement_status=enhanced`, a 138-card
  role profile and 685 relationships) and selects it for `hob/quickdraft`,
  superseding the metadata-only `fd236b38…` object, which stays committed. The
  publication record names the artifact, run, and profile digest, and the
  automated profile refresh reports a retained-enrichment conflict for that
  identity instead of downgrading it, while unrelated identities still refresh.
  The LCI identity is unchanged: its confirmed artifact stores pre-v2 capability
  facts, so no relationship can be projected for it yet. (#573)
- Recover role-bearing enrichment offline. `republish-enrichment` takes the explicit
  generation `--stage` plus the same optional `--ratings-file`, `--source-manifest`, and
  `--draft-source-name` inputs as `generate-profile`, so a confirmed artifact recompiles at
  `early` with its empirical evidence into a schema-3 profile that carries both the enhancement
  and a compiled role profile. The default `--stage metadata` keeps its metadata-only purpose,
  and a role-bearing recovery with missing or unusable inputs exits `1` before any object,
  manifest entry, or publication record is written. (#571)
- Fail `list-enrichment` instead of printing a smaller inventory when a published
  profile object under `<profiles>/objects` exists but cannot be read: the
  per-object read is separated from gzip/JSON decoding in
  `draftomen/enrichment_inventory.py`, so a permission or I/O error exits 1 with
  `list-enrichment failed: Could not read the published enrichment profiles.`,
  while malformed gzip, invalid text or JSON, and non-profile payloads remain
  skippable. (#572)
- Keep enrichment publication provenance across a failed or interrupted publication. The
  durable record in `draftomen/enrichment_publications.py` is written as schema 2 with one
  committed entry per `(set, format)` identity plus at most one pending candidate:
  `publish_profile_publication` records the candidate, writes the manifest entry that names
  the new profile, and only then promotes the candidate, so a failed manifest write or a
  killed process no longer overwrites the provenance of the profile the manifest still
  serves, `filter_enriched_profile_downgrades` protects the retained digest through either
  entry, and a fresh process resolves the leftover candidate against the manifest it finds,
  promoting it when that manifest selects its digest and dropping it when it does not. Plain
  publications never read or write the record, and a schema-1 record still loads. (#570)
- List local enrichment work and where it was published. `list-enrichment` reports
  every run and saved artifact under a store directory with its set, run identity,
  created and reviewed timestamps, review state, relationship and confirmed counts,
  and artifact SHA-256, plus the profiles each artifact was published as, marking an
  identity `orphaned` when the manifest no longer selects the published object, so a
  replaced publication is visible instead of silent. It reads local files only, makes
  no network request and no model call, and defaults to the shared
  `<app data directory>/set-enrichment` store. (#567)
- Recover already-paid enrichment work offline. `republish-enrichment` recompiles
  and publishes one metadata-stage profile from a saved confirmed artifact without
  freezing a guide and without any model call, selecting the newest confirmed
  artifact for the set unless an exact `--artifact` digest or `--run` identity is
  given, and `draftomen/enrichment_publications.py` records `artifact_sha256`,
  `run_id`, `reviewed_at`, `published_at`, and `profile_gzip_sha256` per
  `(set, format)` in `website/public/profiles/enrichment-publications.json`, which no
  website data refresh rewrites or deletes. `filter_enriched_profile_downgrades` now
  reads that record, so an identity whose recorded publication matches its retained
  manifest entry is protected from a plain regeneration even when its retained object
  is missing or unreadable, a record entry that does not describe the retained entry
  never blocks a legitimate replacement, and an unreadable record fails closed. (#566)
- Retain published enriched profiles when an automated website data refresh would
  replace them with plain ones. `draftomen/profile_publication.py` adds
  `filter_enriched_profile_downgrades`, which splits generated replacements into
  accepted artifacts and `EnrichmentDowngradeConflict` records by reading the
  published profile object bytes, and both plain-profile producers —
  `execute_profile_data_refresh` and the refresh workflow's `_materialize_profiles` —
  route every replacement through it before merging, so a downgraded identity keeps
  its manifest entry and object bytes, its object is never rewritten, and the run
  still succeeds; `refresh-profile-data` prints one retained line per conflict,
  `generate_website` records them under `profiles.enrichment_conflicts` and in a
  `### Retained enriched profiles` summary block, and the bundle validator accepts and
  re-validates the new records. Enriched-to-enriched replacement and replacement of a
  non-enriched entry are unchanged. (#561)
- Generate usable profiles from saved confirmed enrichment without new model
  calls. `generate-profile --enrichment PATH` validates the artifact digest,
  frozen guide and card sources, then produces schema-3 profiles with compiled
  roles at the selected evidence-backed stage. Generation recovers eligible
  typed projections from retained local capability facts, preserves the source
  artifact digest and review, and keeps unsupported relationships unchanged.
  Unrepresented conditions fail closed. Clause validation now separates a
  following instruction or activated ability effect from the current clause's
  zones without dropping same-instruction restrictions. Generator version 3
  records the changed deterministic output. (#560)
- Add the simulator-backed native Manual Test Draft acceptance journey (#553):
  `draftomen/qt_gui.py` turns the hidden `--test-draft-smoke` flag into a journey
  selector whose bare form still selects the existing Auto journey while `manual`
  selects the new Manual journey, adds `TEST_DRAFT_MANUAL_PICK_COUNT`, and adds the
  `_TestDraftManualSmokeDriver` behind the narrow `_SmokeControls` port with the
  `_QmlSmokeControls` implementation that locates a control by object name inside the
  running window and activates it with a synthesized Space key, so the driver stays
  testable without a display; the journey drives the real controls in order —
  `testDraftButton`, `testDraftManualModeButton`, and `testDraftStartButton` to start
  a manual draft, `testDraftCloseButton`, a real `wideRecommendationRow2` (or
  `narrowRecommendationRow2`) recommendation row for the first pick,
  `testDraftPickButton` for each of the five picks, then `testDraftButton` and
  `testDraftLeaveButton` to leave — requires the first confirmed pick to be a non-top
  recommendation, and requires every pick to grow the published pool by exactly one
  and to re-render the drafting heading, exits 1 with a named reason on any failed
  requirement or missing capability, and prints one `Test Draft smoke: {...}` manual
  summary line whose `mode`, `set_code`, `picks`, `pool_total`, `non_top_rank`, and
  `status` keys report `manual`, `hob`, `5`, `5`, `2`, and `ok`;
  `tests/bundle_smoke.py` runs both journeys in one invocation behind
  `REQUIRED_MANUAL_PICKS` and validates each journey's summary before printing its own
  compact result; `tests/test_qt_gui.py` covers the selector, the activation order,
  the summary line, the non-top requirement, and the named failures while
  `tests/test_desktop_bundle.py` covers the two-launch argument vectors and the
  summary validation; and `README.md` and `docs/desktop-bundles.md` document the
  developer runbook for the headless, compiled, and interactive runs. (#553)
- Add the developer-only native Test Draft controls to the desktop GUI:
  `draftomen/qml/TestDraftDialog.qml` is the new modal dialog that lists the capability's
  supported set codes with the published default preselected, offers Manual or Auto,
  reports pending and failure text, and dispatches `startTestDraft` and `leaveTestDraft`;
  `draftomen/qml/AppBar.qml` gains a Test Draft action that is visible only while the
  capability is enabled and accented while a simulated draft is active;
  `draftomen/qml/LiveDraftView.qml` gains the Test Draft status indicator, the visible
  failure label, and the Manual Pick button that submits the selected recommendation with
  its published offer generation, so the button stays absent during ordinary Arena
  drafting; `draftomen/qml/Main.qml` mounts the dialog and opens it from the app-bar
  action with focus restoration; the new component is registered in
  `draftomen/qml/qmldir`, `pyproject.toml`, `pysidedeploy.macos.spec`, and
  `pysidedeploy.windows.spec`; and `tests/test_qt_gui.py` gains offscreen QML interaction
  tests covering the opt-in absence, the set and mode dialog dispatch, the Manual pick
  dispatch, the pending and failure states, and leaving the run. (#552)
- Package and smoke-test the native Test Draft (#548):
  `.github/workflows/native-bundles.yml` now syncs the locked `draftmancer` extra with
  `uv sync --locked --extra draftmancer` and keeps `--extra draftmancer` on every build-path
  `uv run` in the `native-bundle` job, so every command there requests the environment —
  the base dependencies plus the optional transport — that the sync step installs before
  Nuitka packages it, while the two
  `tests/bundle_smoke.py` smoke steps stay extra-free so they prove the artifact in an
  environment that does not provide the transport; both `pysidedeploy.macos.spec` and
  `pysidedeploy.windows.spec` declare `--include-package=socketio`, so the bundle carries the
  Socket.IO transport that `draftomen/draftmancer.py` imports lazily for the developer Test
  Draft, while wheel, Homebrew, and source startup keep `python-socketio` optional;
  `tests/bundle_smoke.py` now runs two ordered compiled launches inside one temporary
  directory — the existing mock launch with `--provider mock --smoke-test
  --verify-bundled-profile` and its isolated `--app-dir`, then a default live start with
  `--provider live --offline-profiles --no-startup-scan --smoke-test`, its own app directory,
  an isolated empty `Player.log`, and a screenshot that must be non-empty — and gains an
  opt-in `--test-draft` manual journey mode that rejects those three journey flags unless
  `--test-draft` is given, validates its pinned `--draftmancer-dir`, `--scryfall-bulk-file`,
  and explicit `--app-dir` inputs, probes the Draftmancer endpoint before and after the run
  without ever starting, stopping, or configuring the service, drives the compiled GUI
  through the new hidden `--test-draft-smoke` flag, and requires the cross-process
  `Test Draft smoke: {...}` summary before printing its own compact result, decoding
  captured bundle output as UTF-8 so it cannot fail locale decoding;
  `draftomen/qt_gui.py` gains the hidden `--test-draft-smoke` flag and the
  `_TestDraftSmokeDriver`, which starts the capability's published default set code, reports
  the completed draft and build, leaves the simulated session, and bounds the journey at
  900 seconds, reporting a capability error immediately instead of waiting out that bound,
  so the app gives the reason before the helper's own bound; and
  `docs/desktop-bundles.md` documents the extra-aware build path, the two-launch helper, and
  the manual native journey.
- Add the developer Test Draft opt-in to the native GUI and the serialized worker
  lifecycle behind it (#547): `draftomen/qt_gui.py` accepts `--draftmancer-dir` to pin a
  Draftmancer checkout beside `--scryfall-bulk-file`, `--test-draft-server-url`, and
  `--test-draft-timeout`, builds the runtime factory only behind that explicit opt-in,
  and leaves the mock provider and every run without the flag on the unchanged
  Arena-only contract; `draftomen/qt_adapter.py` publishes the immutable
  `TestDraftSessionState` (capability, authoritative source, phase, mode, set code,
  supported and default set codes, pending flag, opaque `offer_generation`, and error)
  with the `TestDraftFactory` boundary and the `startTestDraft`, `pickTestDraft`, and
  `leaveTestDraft` provider intentions, and runs that lifecycle on the existing worker
  thread, so the Arena `LiveSession` stays retained while a separate simulated source is
  authoritative, Arena snapshots, image completions, and profile refreshes are dropped
  by their source generation while simulated snapshots are dropped by their runtime
  generation, manual picks submit at most once per published offer generation, leaving
  restores the retained Arena session with exactly one poll, and the splash,
  contextual-scoring, and AI-enhanced preference values are shared with the simulated
  session and replayed onto Arena on leave; `draftomen/card_data_client.py` gains
  `cached_card_data_set_codes(...)` and `draftomen/test_draft.py` now exports the shared
  `DEFAULT_TEST_DRAFT_*` constants and accepts an injected `CardImageService`, so the
  offered sets intersect the pinned checkout with locally cached card data.
- Make the test-draft runtime cancellable and reusable (#546):
  `draftomen/test_draft.py` exposes `create_test_draft_runtime(...)`, which performs the
  supported-set, card-data, Scryfall-identity, and profile-source preflight and returns a
  `TestDraftRuntime` owning the isolated source-less `LiveSession`, the Draftmancer
  adapter, the `TestDraftController`, and the implicit simulation directory;
  `TestDraftRuntime.cancel()` wakes a blocked connection, start, or pick operation
  without acquiring the controller lock, without waiting for in-flight session
  publication, and without disconnecting the client, while `TestDraftRuntime.close()`
  retires the controller, session, and temporary directory exactly once in reverse
  ownership order, unwinds partial construction, and reports every construction failure,
  including the implicit simulation directory, as a startup `TestDraftError`;
  `supported_test_draft_set_codes(...)` reuses the existing Draft Omen/Draftmancer
  capability intersection, so HOB is offered only when both sides advertise it;
  `DraftmancerAdapter` opens the transport without blocking on the namespace handshake
  and waits for that handshake, `startDraft`, and `pickCard` on its own condition with a
  public terminal `cancel()`, emits through a Socket.IO callback instead of the
  transport's blocking `call()`, ignores late acknowledgements after a terminal outcome,
  records completion before publishing it, and keeps `close()` as the only
  client-transport teardown, so a blocked operation returns immediately on cancellation;
  and `run_test_draft_auto(...)` keeps its signature, ordered picks, build result, and
  isolated persistence.
- Add the UI-neutral test-draft controller and headless `draftomen-tui test-draft`
  command (#538): `draftomen/test_draft.py` exposes `TestDraftController` for explicit
  Manual confirmation of one inspected offer and recommendation-driven Auto advancement
  over `LiveSession` snapshots, with `TestDraftError` preserving the failure stage, the
  accepted steps, and the last trustworthy snapshot; `run_test_draft_auto(...)` drafts a
  full event through production scoring and the normal `RequestBuild`, keeps simulated
  draft state and audit records in an isolated simulation directory while card-data and
  profile sources stay in the normal application directory, and the command prints one
  `Pack N pick M: <card> (grpId <id>)` line per accepted pick before the unchanged
  deck-builder report.
- Add the pinned Draftmancer typed-event adapter and deterministic protocol
  smoke helper for local three-pack development drafts. (#537) The helper
  resolves Draftmancer printing identities through a locally downloaded
  Scryfall default-cards bulk file without per-card API calls; the required HOB
  smoke completes all 42 picks across three packs and verifies the typed event
  stream, final pool, and persisted source-less `LiveSession`.
- Accept typed `DraftEvent` ingestion directly on `LiveSession` (#536):
  `LiveSession(log_path=None, ...)` builds a deliberate source-less session
  with no `LogFollower`, keeps the incremental parser so `process_lines`
  stays the single Arena-line path, and returns the current snapshot from
  `poll_once`, `scan_startup_files`, and setup-status refresh without
  filesystem work; the existing per-event orchestration (store persistence,
  scoring, profile and card-data activation, audit records, pool evolution,
  ordered event publication, completion) moved unchanged into the new public
  `LiveSession.process_events(events=...)` entry point, which `process_lines`
  now calls after per-line parsing and parser login recovery, so parsed Arena
  lines and direct typed producers share one ingestion boundary.
- Publish the confirmed enriched HOB QuickDraft profile snapshot and manifest entry generated by `enrich-set`.
- Publish the confirmed `enrich-set` result into the production profile tree instead of
  only its local output directory: Confirm now installs the metadata-only QuickDraft
  object at `website/public/profiles/objects/<gzip_sha256>.json.gz`, merges its entry
  into the existing `website/public/profiles/manifest.json` through the shared
  `publish_profile_object` and `merge_profile_manifest_artifacts` publication
  primitives, and reports `published_profile_object`, `profile_sha256`,
  `gzip_sha256` and `profile_manifest`; the content-addressed object is installed
  before the manifest so the manifest stays authoritative, an identical
  republication rewrites neither the object nor the manifest, an absent or
  malformed repository manifest fails closed with `PROFILE_PUBLICATION_ERROR`
  rather than synthesizing one, and Cancel still publishes no profile. (#532)
- Resolve relationship candidates with a role-anchored local matcher (#527):
  the Oracle-text regex pruning is gone, and each constructed candidate now
  carries one deterministic verdict over the v2 capability `action`, `zone`,
  and `qualifier` fields — every declared mechanism
  (`token-go-wide-payoff`, `token-death-payoff`,
  `token-sacrifice-outlet`, `discard-recursion-payoff`,
  `loot-recursion-payoff`, and `mill-graveyard-payoff`) decides locally,
  an explicit structured-field conflict vetoes the pair, and a field the
  parameters do not settle leaves it for the model; only residual pairs
  reach the 20-pair validation batches, so the HOB corpus pays for zero
  model validation batches while every pair keeps a truthful `local` or
  `model` basis and the published artifact records the zero-cost
  `local-pair-matcher-v1` run beside the paid work it did not replace.
- Tolerate per-item card extraction violations and recover them locally
  (#527): a card response that violates one item of the capability contract
  now keeps its other items instead of discarding the whole response, and a
  stored all-or-nothing malformed card result is re-parsed from the paid
  response it retains under an invocation-independent run identifier, so a
  resume repairs the record with no additional model call, no store write,
  and byte-identical provenance across reruns.
- Report pair resolution and validation budget in the HOB harness (#527):
  the report gains `candidates.resolution` with the local and residual pair
  counts, the local share, and the planned relationship validation batch
  count, and a complete unlimited full-source run now fails acceptance
  below 80% local resolution or above 60 relationship validation batches.
- Cut relationship-validation enrichment cost: candidate validation now
  sends bounded batches of 20 pairs per model call instead of one call per
  pair, a local mechanism-compatibility filter prunes pairs whose oracle
  texts cannot express the mechanism before any paid call, and per-batch
  work identities keep runs resumable at batch granularity. (#432)
- Carry matcher-ready structured parameters on card capabilities (#526):
  extracted card capabilities now require a closed primary `action`, a
  `zone`, and a `qualifier` object (card types, token restriction,
  subtype, mana value) alongside the existing fields; card extraction
  requests move to the dedicated `draftomen-card-capability-extraction-v2`
  prompt and response schema while guide extraction stays on its v1
  contract, so previously paid card responses are re-acquired under the
  new identities while guide work is reused, and stored relationship
  results that predate the card v2 fields are revalidated from their
  already-paid responses without a new request.
- Skip end-of-pack handshake picks in `backtest` (#432 follow-up): Arena
  sends a one-card `BotDraftDraftPick` request with `PickNumber` 14 after
  the last pick of each pack, and persisted drafts carrying those records
  crashed backtest with a ledger stage error; such picks are now reported
  as skipped rows with an explicit reason instead of aborting the report,
  and the skipped-picks footnote names the new reason. (#432)
- Expose enhancement availability and control in the desktop interface
  (#519): the shared `enhancement_availability` snapshot state reaches QML
  through the existing plain-value translation, Settings gains an
  `AI-enhanced suggestions` guidance row whose switch dispatches the
  existing `ChangeAiEnhancedSuggestions` command only when availability
  permits it, and the status strip gains a compact enhancement label with
  the same offline/no-live-model copy in its tooltip and accessible
  description. (#519)
- Render the shared enhancement availability in `watch --plain` (#518):
  plain-text output gains a `Status:` enhancement line beside the profile
  status that announces `AI enhancement: On for {set}` with the
  profile-backed offline copy when the active set can use enhanced
  suggestions and republishes the session's own set-specific message
  verbatim for `not-enhanced`, `incompatible`, `unavailable` and `disabled`
  states; unchanged statuses are not repeated across polls and the
  announcement resets when the active set disappears. (#518)
- Render the shared enhancement availability in the Textual interface (#517):
  the status bar gains an `AI enhancement` label that shows the exact
  `On`/`Off` profile-backed offline copy for the `available` and `disabled`
  states and republishes the session's own set-specific message verbatim for
  `not-enhanced`, `incompatible` and `unavailable` sets, while a new `e`
  binding named `AI enhance` dispatches the existing
  `ChangeAiEnhancedSuggestions` preference command only when the shared
  availability permits it — the footer control stays visibly disabled and
  non-dispatching for the other three states through Textual's
  `check_action` gate, refreshed on every session publication. (#517)
- Expose AI-enhanced relationship suggestions as an explicit, user-controlled
  session capability (#440): a new `enhancement_availability` snapshot field
  classifies the active set as `available`, `not-enhanced`, `incompatible`,
  `unavailable` or `disabled` from the set profile's confirmed enhancement,
  its role compatibility, participant resolvability against the loaded card
  database and the user preference, so frontends can render why enhanced
  suggestions are or are not in effect; a new `ChangeAiEnhancedSuggestions`
  command toggles the preference, re-scores the current pack, invalidates the
  backtest result and republishes the invariant-owned availability state;
  `PickEngine`, `project_pool_role_ledger` and `generate_backtest_report` gain
  an `enhanced_relationships_enabled` gate that removes the typed relationship
  synergy term and empties ledger `relationship_support` when the capability
  is off, while the new `relationship_enhancement_is_compatible` predicate
  fail-closes on profiles without a compiled role profile or with
  relationships whose participants cannot resolve; and the mock provider adds
  `not_enhanced` and `enhancement_incompatible` scenarios plus preference
  handling for deterministic frontend development. (#440)
- Calibrate the typed relationship scoring against an offline HOB backtest
  (#510): the nine pre-calibration `0.5` support factors are settled as
  code-owned constants — the two HOB-observed token mechanisms keep their
  deterministic same-card factor and the other seven retain the conservative
  uniform value because no outcome labels support mechanism-specific strengths —
  and a new tracked `hob-relationship-scoring` fixture pair plus
  `scripts/hob_relationship_scoring_smoke.py` prove the effect end to end
  without network access: one persisted pre-pick draft is scored under the
  compiled enhanced profile, the otherwise identical enhancement-removed
  profile, and the all-context-disabled control, exposing exact same-card
  raw-score deltas of `0.190244` (token-go-wide-payoff) and `0.205793`
  (token-sacrifice-outlet), a neutral unsupported row, a saturation row
  whose recommended card is itself the relationship target while the
  generic synergy term already fills `MAX_SYNERGY_TERM`, so the `0.75`
  relationship increment is genuinely clipped, byte-identical determinism
  across repeated controls, unchanged persisted state bytes, and a
  privacy-safe canonical report that carries only allowlisted evidence. The
  token-go-wide-payoff target clause is disclosed as a proxy through the
  report's `relationship_projection_notes`: the closed prerequisite
  vocabulary cannot express the payoff's other-creatures anthem, so the
  flash-condition requirement is encoded without the stated Human subtype.
  (#510)
- Apply bounded, source-bound typed relationship support to pre-pick draft
  recommendations: a confirmed schema-3 relationship whose typed prerequisite
  projection is satisfied by a drafted card that survives the likely-deck
  projection may now add one bounded synergy increment to its exact offered
  target card. `draftomen.pool_ledger` gains an immutable `RelationshipSupport`
  record, a `relationship_support` ledger field serialized for audit, and a
  fail-closed matcher that dispatches the nine approved mechanisms over the
  typed clauses only (exact card identities, compiled role profiles, canonical
  prerequisite strings, no claim/quote/guide/run text). `draftomen.pickengine`
  folds the matched signal into the existing synergy term under the current
  `MAX_SYNERGY_TERM` cap with one uniform pre-calibration factor of `0.5` per
  mechanism, renders "Confirmed relationship support" evidence in the detailed
  rationale, and selects a single maximum instead of stacking findings, copies
  or quantities. Completed-pool evaluation stays relationship-neutral and
  historical replay/calibration remains #510 work. (#509)
- Establish one shared typed relationship prerequisite contract in the new
  `draftomen.semantic_relationship_records` module: an accepted relationship may carry an
  optional directional `prerequisite_projection` whose atomic clauses bind each controlling
  cost, trigger, condition, threshold and supplied output fact to one exact frozen Oracle
  ability paragraph, a closed color/type/zone/controller/quantity/timing vocabulary and the
  complete indices of the capability prerequisites it discharges, with shared validators that
  decline to project incomplete, ambiguous or unsupported prerequisites instead of inventing
  constraints, while a prerequisite that contradicts its own source evidence becomes a
  rejected diagnostic rather than an advisory relationship; `CardRelationship` moves to that
  module and keeps every legacy descriptive
  field, artifacts and profiles without a projection stay loadable and serialize without the
  new key, and relationship duplicate identity now carries the projected direction so
  reversed and distinct-capability relationships no longer collapse. Relationship validation moves
  to the pinned v2 request and response contract while guide and card extraction stay on their
  existing version, so retained v1 relationship results stay readable but are never reused for a
  v2 request. (#508)
- Add the interactive terminal `enrich-set` command that turns the UI-neutral
  set-enrichment workflow into one operator journey on the packaged `draftomen-tui`
  executable: `draftomen-tui enrich-set SET --guide-url URL --output-dir PATH` streams one
  flushed stderr line per guide, capability, candidate and relationship progress event with
  completed/total counts, percentages, tokens, live and projected cost, and executed/reused
  work; prints a plain-text review whose sections separate guide mechanics, Oracle-validated
  card mechanic support grouped by capability role, format/archetype/uncategorised strategy
  claims, named strategy claims with their resolved card names, projected inferred synergies,
  aggregated uncertain reasons, rejected and malformed diagnostics with deterministic subject
  labels, source, guide, model and prompt provenance, the full run, work, card-data and
  pending artifact paths, and the reconciled final accounting; defaults every ambiguous
  decision point — blank input, `Cancel`, end of input, an interrupt — to Cancel, accepts only
  an exact `Confirm`, and reports one-shot invalid input as a cancellation; delegates every
  reviewed-artifact and profile transition to `finalize_set_enrichment` and never generates a
  profile itself, so Cancel prints `profile=not-published` while a Confirm reports the profile
  path, the generation report, and the matching profile and gzip checksums; returns 130 with
  the resumable-work location when analysis is cancelled or interrupted while keeping the
  durable prefix, and reduces every workflow failure to one bounded, path-free
  `enrich-set failed:` line with exit code 1 — retaining the reviewed artifact path when
  confirmation failed after publication of the review. (#504)
- Serve the reviewed LCI QuickDraft enrichment from the production profile tree:
  `website/public/profiles/objects/` gains the schema-3 enriched object and
  `website/public/profiles/manifest.json` now lists it for `lci`/`quickdraft`, so
  clients fetch the enriched profile from the default manifest URL they already
  use instead of an opt-in development tree. The published object is
  byte-identical to the reviewed artifact and keeps its enrichment provenance
  digest.
- Run one set-enrichment analysis as a resumable, UI-neutral workflow through
  `analyze_set_enrichment`, and publish its reviewed outcome through
  `finalize_set_enrichment`, instead of leaving the extraction engine, the
  durable work store and the profile publisher to a future interactive surface:
  the module resolves one output root and confines every cache, run, source, work
  and artifact path to it, re-validating the layout at each phase boundary and
  immediately before publishing and rejecting any nested symlink in the source or
  profile tree, acquires the pinned card data and freezes the guide under
  `enrichment-runs/<set>/<guide-key>/` without clobbering an existing freeze —
  re-validating a reused freeze against the acquisition path's URL rules and a
  strict integer schema version — and replays the card-to-card
  analysis over durable content-addressed work identities, so a compatible rerun
  reuses the completed prefix without a replacement paid request. Analysis
  reports the guide, capability, candidate and relationship phases; ordered
  progress events; running token and cost accounting — including cached input
  tokens — reconciled against exactly one durable model run per request, with a
  null response cost disabling the projected-final-cost claim; globally namespaced
  findings; and the accepted, uncertain, rejected and failed counts, keeping
  candidate omissions out of the failed count. Cancellation before each paid
  request and an interrupted analysis preserve the durable prefix, and a
  provider failure raises a bounded, path-free error with no artifact. A
  completed analysis publishes a pending artifact under the guide-keyed
  artifacts directory and leaves it in place for review; a decision records a
  distinct content-addressed reviewed artifact, installing it without clobbering
  an identical existing object, and rejects an incomplete or already reviewed
  analysis, a blank reviewer ID, a naive timestamp, a timestamp preceding the
  artifact, and a decision that is not an `EnrichmentReviewDecision` value; any
  failure after that review publication carries the persisted reviewed artifact
  on the error. It generates the metadata-only QuickDraft schema-3 profile plus
  its `generation.json` — with matching profile and gzip checksums — only for an
  explicit operator Confirm. Cancel records a cancelled artifact and publishes
  nothing; confirming nothing publishable fails closed with `NO_PUBLISHABLE_ERROR`;
  and a publication failure keeps the confirmed review artifact and leaves any
  existing generation marker authoritative. (#503)
- Compile a confirmed semantic-enrichment artifact into local profile
  generation instead of leaving schema 3 unreachable: `generate_set_profile(...)`
  and `generate_local_profile_artifacts(...)` accept one optional keyword-only
  `enrichment` artifact, `compile_profile_enhancement` is the only schema-3
  writer, and the generation report records the compiled block's privacy-safe
  provenance in an `enhancement` object rather than any guide text, oracle text,
  reviewer identity, or local path. Compilation fails closed before any profile
  bytes exist — an unconfirmed or cancelled review, an artifact `set_code` that
  does not match the requested set, card data whose semantic set-source digest
  differs from the generation card database (a limited-card artifact is rejected
  by design), a card-data identity that cannot be a profile identity, a
  published identity (guide, run, provider, or model) that looks like a local
  filesystem path (absolute, home-relative, or `./`/`../`-relative), or no
  accepted mechanic claim and no confirmed relationship — and each rejection is
  a bounded, path-free message that publication re-raises unchanged. Validation
  also reconciles the report's provenance against the published block. An
  unenhanced generation keeps schema 1 or 2 with byte-identical report bytes and
  no `enhancement` key, a rejected artifact leaves no output directory, and an
  identical replay writes no new object. (#437)
- Carry reviewed model-assisted set enhancement in an explicit schema-3 profile
  block instead of leaving it indistinguishable from empirical evidence: an
  `enhancement_status` of `enhanced` or `not-enhanced` plus a self-contained
  `enhancement` object built from the merged semantic-enrichment vocabulary —
  the artifact and set-source digests, the pinned card data, the pinned cards,
  guides and model runs, the accepted mechanic and relationship findings, and
  the artifact review with its own confidence. The block must cover exactly the
  declared card data, carry at least one accepted finding, hold globally unique
  finding IDs, resolve every finding's run, guide and card reference, and carry
  a confirmed review; an unconfirmed, mismatched or incompatible block is
  rejected rather than partially read, and a schema-1 or schema-2 payload that
  declares enhancement data is rejected rather than silently dropped. Schema-1
  and schema-2 artifacts keep their canonical bytes and report themselves as not
  enhanced, model-assisted claims never enter the empirical `synergy` field, and
  the enhancement compiler is the only schema-3 writer. (#436)
- Decide a `token-death-payoff` relationship from its two frozen participants
  instead of the model's sampling draw: an enabler that creates a creature token
  and a payoff that rewards creatures dying is valid without the enabler's text
  showing the token dying, while a payoff whose quoted reward is restricted to
  nontoken creatures is not declared. Prompt guidance cannot make identical
  evidence receive one verdict — fresh draws of the same pairs arrived 2
  accepted / 2 rejected and 0 accepted / 4 rejected — so the rule is read in
  `parse_relationship_validation_response` before the model's verdict, keyed on
  the declared mechanism, the two participants' roles and the payoff's quoted
  evidence, with the relationship prompt and every work identity left
  byte-identical. The re-derived HOB run answers R5 as an accepted relationship,
  changes no verdict of any other mechanism, and passes acceptance for the first
  time. (#496) (#472)
- Record `token_maker` for a quoted ability that creates a creature token, even
  when the same ability already carries the role of its trigger condition, so a
  landfall payoff or an attack trigger that makes a creature token still pairs
  with a token payoff instead of depending on one sampling draw. An artifact
  creature token qualifies, while a Treasure, Food or Clue token, or a
  quotation that only mentions a creature token, adds nothing. The recorded
  re-run over the frozen HOB sources constructs and accepts
  `token-go-wide-payoff` (`103503` → `103381`) and `token-sacrifice-outlet`
  (`103492` → `103491`), the two expectations the run before it could not
  construct; `acceptance.passed` stays `false` on `token-death-payoff`
  (`103531` → `103448`) alone. (#494) (#495) (#472)
- Match a reviewed HOB mechanic against exact card Oracle evidence as well as
  the guide quotation, so a complete run can evidence `Adventures`, `Hone
  Counters` and `Amass` from the canonical card artifact instead of the one
  guide sentence the extraction happens to quote, and re-author the
  `103531` → `103448` expectation onto `token-death-payoff`, the declared rule
  a token maker and a death payoff can reach. The first complete run under the
  new expectations matched all seven reviewed mechanics — `Adventures`, `Hone
  Counters` and `Amass` only through card Oracle evidence — and three of seven
  relationships, and it failed acceptance on `token-go-wide-payoff`
  (`103503` → `103381`) and `token-sacrifice-outlet` (`103492` → `103491`),
  absent because neither enabler is assigned `token_maker`, and on
  `token-death-payoff` (`103531` → `103448`), whose constructed pair the
  validator rejected. (#472)
- Keep a static ability's card-capability role when the same Oracle text also
  states a keyword ability, so an anthem or a creature-count payoff is a
  `go_wide_payoff` on a card that also recruits and can pair with a token
  maker instead of being replaced by the keyword's role. (#489)
- Define every card-capability role in the set-independent vocabulary and carry
  that glossary, together with the card's declared mana value, power, colors and
  produced mana, inside the pinned card request, so the model assigns a role only
  when a quoted ability satisfies its definition, `sacrifice_fodder` explicitly
  excludes token producers, and the new `token-death-payoff` mechanism pairs
  creature tokens with death payoffs. (#488)
- Re-author two reviewed benchmark relationships that named a mechanism the role
  vocabulary cannot reach: `103492` → `103491` and `103531` → `103458` now expect
  `token-sacrifice-outlet`, the interaction their card texts actually produce and
  the mechanism the paid run already accepted for both pairs, and the benchmark
  records the unassigned `sacrifice_fodder` role, the remaining unreachable
  expectations and the extraction misses behind them. (#472)
- Decide a triggered ability's card-capability role from its trigger event before
  its effect, so an ability that triggers when one or more creatures die is a
  death payoff and can pair with sacrifice fodder. (#485)
- Retain guide findings whose referenced card IDs are not all named in the claim
  for review with the unverifiable references dropped, instead of discarding the
  whole finding and its exact guide evidence. (#472)
- Verify a complete set analysis against reviewed expectations: a committed
  HOB benchmark pairs a frozen Draftsim guide with required mechanics and
  relationship expectations bound to exact Oracle evidence, and a run harness
  enforces a hard USD ceiling, reuses durable work across interruption,
  reports per-card outcomes, token and cost accounting, omission reasons and
  benchmark matches, and proves set profiles stay untouched. (#472)
- Accept the guide and card extraction response schemas against strict
  structured-output validation, which rejects `uniqueItems`, while the
  response validators keep enforcing array uniqueness and non-empty evidence,
  so live set enrichment can run against the provider. (#472)
- Run a complete set analysis through a UI-neutral resumable service that
  coordinates guide, card, candidate and relationship phases over frozen
  sources and a caller-owned work store, reuses matching durable work, exposes
  immutable progress and cost accounting, supports cooperative cancellation
  and interruption-safe resumption, and returns a pending-review result
  without writing set profiles. (#481)
- Validate constructed relationship candidates through a pinned prompt and
  response schema that bind each verdict to the candidate identity and its
  exact Oracle evidence, persist validated relationships under a durable
  relationship work kind, and never turn fabricated, foreign or incomplete
  evidence into an accepted relationship. (#480)
- Persist resumable set-enrichment work through a caller-owned
  content-addressed store that matches input, model configuration, prompt and
  schema hashes before reusing work, keeps raw responses with trusted
  accounting and validated results across interruption, and never reports
  incomplete, corrupt or conflicting artifacts as completed successful work.
  (#470)
- Construct bounded compatible relationship candidates from validated card
  capabilities by indexing typed roles, emitting stable enabler-to-payoff candidate
  packages that retain exact participant identities, evidence, prerequisites,
  timing, zones and quantities, and enforcing an explicit evaluated-pair budget with
  deterministic per-mechanism omission diagnostics instead of enumerating all
  possible card pairs. (#469)
- Extract typed source-bound capabilities from one complete canonical card and
  all of its faces, binding exact Oracle evidence, semantic role, quantity,
  timing, zones and structured prerequisites to the selected card and face
  while retaining unsupported, foreign or fabricated candidates as diagnostics
  and keeping every source-valid interpretation uncertain for semantic review.
  (#474)
- Build deterministic guide extraction requests from frozen guide and card
  inputs, and parse untrusted responses into source-bound format findings,
  mechanics, archetypes and named interaction claims with exact evidence,
  explicit malformed, successful-empty, uncertain and rejected outcomes, and
  conservative acceptance that keeps an exact quotation as an uncertain guide
  claim rather than an Oracle-validated relationship. (#473)
- Make CI signals deterministic by pinning the uv version in every GitHub
  Actions workflow and waiting for the desktop card-preview explanation to
  settle its scroll position before asserting it.
- Submit strict structured-output requests to OpenRouter through a bounded,
  standard-library client that reads its credential only from
  `OPENROUTER_API_KEY`, pins the model, JSON schema and reasoning effort at
  construction, requires provider parameter support, and returns generated
  content separately from trusted API token, cache, provider and billed-cost
  metadata without parsing findings, writing profiles, or mutating production
  artifacts. (#447)
- Acquire user-provided Draftsim guides through a bounded, standard-library
  HTTPS client that enforces allowed hosts, same-origin redirects, response
  size, timeout and UTF-8 content rules while returning verbatim source,
  SHA-256, final URL and retrieval time without writing profiles or
  production artifacts. (#446)
- Define a versioned, strictly validated semantic-enrichment artifact that
  preserves Oracle-derived facts and advisory guide claims separately, records
  card and package relationships with explicit prerequisites, keeps uncertain
  and rejected findings out of the confirmed collection, and pins card, guide,
  prompt, schema, reasoning, usage, and cost provenance in canonical JSON.
  (#433)
- Benchmark pinned local Qwen3.5 4B and 9B Oracle-text extraction across a
  frozen ELD snapshot, retaining evidence, telemetry, and a stop decision
  without changing production scoring or publication. (#426)
- Publish contextual-evidence availability and exact or fallback source formats
  from immutable live-session snapshots, with an accessible desktop status that
  stays coherent across profile and scoring-mode transitions. (#413)
- Repair GitHub-hosted profile refreshes through the official 17Lands API hostname and canonical hosted event format names.
- Render detailed pick rationales as base rating plus material drafter-facing
  deck-fit reasons, omitting rounded-zero and internal bookkeeping while
  retaining structured scoring evidence. (#424)
- Publish QuickDraft profiles from eligible same-set Premier/Traditional
  aggregate evidence when exact coverage is incomplete, preserving actual
  source provenance and replacing fallback sections on later exact refreshes.
  (#421)
- Compose explicitly supplied same-set aggregate ratings independently by card
  and color pair, with versioned source provenance and conservative cross-format
  confidence for QuickDraft fallbacks. (#420)
- Generate hosted profiles through aggregate-only staged acquisition, retain
  prior empirical profiles when evidence is unavailable, and publish canonical
  batch provenance without exposing diagnostic inputs. (#416)
- Add explicit aggregate-only profile acquisition for Oracle metadata and
  17Lands card/color evidence, with verified-cache fallback and privacy-safe
  provenance preserved through staged generation and batch reports. (#415)
- Compile deterministic semantic card roles into EARLY empirical profiles so
  contextual scoring can use Oracle metadata before public draft data exists.
  (#410)
- Show each ranked plain-watch card's unchanged concise pick rationale directly
  below its row while preserving buffered publication identity and replay output.
  (#405)
- Explain why the top DO recommendation outranks the runner-up using retained
  scoring evidence, preserve the comparison across display sorting, and record
  it in decision audits without changing evaluation identity. (#398)
- Show the unchanged top-two DO comparison beside confidence in the TUI,
  plain-watch pack footer, and desktop Live Draft header while preserving its
  DO-order meaning across display sorting and buffered publications. (#399)
- Prevent pull-request CI runs for generated-only website card-data and profile
  refreshes while retaining source pull-request and master-push coverage.
- Classify active and historical profile refresh formats at expansion level,
  keeping every supported format in the expansion's lifecycle partition.
- Center and theme the live ratings-refresh confirmation consistently with the
  About and Settings dialogs while preserving keyboard focus and commands.
- Show grades for empirical profile ratings by applying the existing 17Lands
  grading scale to the published positive-sample GIH distribution.
- Fetch hosted card metadata when restoring a completed draft with an empty
  local cache, while keeping active recovered drafts offline.
- Show unchanged concise pick rationale in compact desktop card previews and
  unchanged detailed rationale in focused intel, with wrapped plain text,
  retained scrolling and no pick rationale in build previews. (#389)
- Show each plain-watch pack's unchanged concise top recommendation immediately
  after its ranked rows while preserving event-specific text for buffered packs
  and omitting recommendation output when none is available. (#388)
- Show each focused offered card's unchanged session pick rationale below its
  TUI facts, keep it mouse-wheel accessible in short terminals, and omit pick
  rationale from build context. (#387)
- Add deterministic TUI CI coverage proving hosted profile refresh workers stay
  blocked while keyboard input remains responsive.
- Add immutable per-card pick rationale with exact evidence and score accounting,
  publish concise and detailed explanations through sessions and audits, and
  include detailed rationale in every nonempty replay pack. (#355)

- Add an explicit shared-engine contextual-adjustment mode that can disable
  additive contextual terms while retaining profile-backed base scoring and
  non-contextual evidence. (#380)
- Add the default-enabled live-session and backtest contextual-adjustment
  mode with immutable state, explicit commands, immediate local rescoring,
  stale comparison invalidation, and no toggle-triggered external work; deck
  construction remains independent. (#381)
- Add the persisted desktop Settings → Contextual pick scoring switch,
  defaulting off while retaining the shared API/session default-enabled
  contract; it re-scores current and later packs and backtests, survives a
  fresh-process restart, and remains independent of profile refresh/cache and
  deck construction. (#382)
- Native live startup now defaults to the production hosted profile manifest,
  supports explicit HTTPS overrides and profile-only `--offline-profiles`,
  and leaves static card-data, card-image, and card-metadata policies
  unchanged. Existing ratings refresh controls use the shared hosted-profile
  lifecycle, reporting `updated` or `unchanged` outcomes and retaining the last
  usable cache or deterministic fallback as applicable when refreshes fail, go
  offline, or find no profile, while preserving visible 17Lands attribution.
  (#354)
- Default terminal `watch` profile loading to the production manifest, add
  `--offline-profiles` for profile-only offline mode, and retain cached or
  deterministic-fallback ratings when hosted refreshes fail. Producer,
  publication, and release boundaries remain separate. (#353)
- Report profile-refresh publication as successful after verifying the generated
  commit reached `master`, even when GitHub PR merge metadata is delayed or
  unavailable; keep master verification failures fatal.
- Isolate recoverable ratings errors to the active set at snapshot publication:
  hide inactive-set errors while retaining nondismissed errors for return,
  remove dismissed errors, and make Retry queue the active set's forced
  hosted-profile refresh without disturbing unrelated operation errors.
- Remove direct provider-loader callbacks, cache/progress machinery, and raw
  ratings surfaces from normal terminal and native live factories; TUI,
  plain-watch, CLI `watch`, and Qt now use the shared hosted-profile lifecycle
  while preserving configured manifest overrides. (#370, #371)
- Complete the normal `LiveSession` provider cutover: profile state is the sole
  live ratings authority, cache-first startup and deterministic no-provider
  scoring/build/backtest fallback remain intact, and explicit producer plus
  separate offline/domain cached-provider workflows remain supported. (#373)
- Migrate shared-session regression fixtures to profile-backed inputs or
  deterministic fallback and carry the lifecycle contract through end-to-end
  adapter workflows, including refresh adoption, failure retention, and
  shutdown guards. (#372, #374)
- Propagate explicit hosted-profile refresh requests with `force=True`, bypassing
  only the manifest TTL while preserving offline, authority, validation, and
  non-regression safeguards and usable ratings during refresh. (#367)
- Route explicit ratings-download and recoverable ratings-retry actions through
  that forced hosted-profile lifecycle, coalesce repeated requests, and update
  recommendations in place after validated adoption; TUI and Qt retain existing
  actions and plain-watch adds no command UI. (#368)
- Keep hosted-profile refresh generations scoped to the active lifecycle, rejecting obsolete completions on set/account/draft changes, clear, and stop without restarting on ordinary picks or repeated same-lifecycle detection. (#360)
- Use cached empirical profile ratings immediately for live scoring and keep
  deterministic fallback scoring provider-independent. (#361)
- Adopt hosted refreshes atomically across profile identity, profile-derived
  freshness, current-pack scores/context, and recommendations; retain strongest
  usable authority on outage, invalid, or weaker results and avoid rescoring
  unchanged outcomes. (#361)
- Use hosted card and aggregate pair estimates in recommendation scoring, with exact canonical matching, deterministic legacy fallback, and no provider or lazy scoring requests. (#351)
- Keep profile-refresh publication checks deterministic by evaluating fixture
  ratings against their frozen test clock. (#351)
- Add guarded profile-refresh generation-artifact publication with validated
  full-success automatic merges, immutable partial review snapshots, and
  stale-base, failure, and unchanged-run safeguards. (#345)
- Add the generation-only scheduled and manually dispatched profile-refresh
  workflow with read-only execution, structured failure evidence, and
  successful generated-asset bundles. (#344)
- Use cached ratings or a local fallback for live locked-pair scoring without lazy 17Lands requests, while retaining the current-pack individual win-rate display and visible 17Lands attribution. (#339)
- Add the local `refresh-profile-data` producer command for deterministic set
  selection, cached aggregate 17Lands ratings, validated content-addressed
  profile publication, and bounded partial-failure reporting. (#338)
- Add the initial read-only CI profile-refresh evidence workflow as a
  generation-only, publication-independent baseline. (#303)
- Bundle the immutable HOB/QuickDraft metadata-only baseline in native
  applications with validated offline fallback and hosted refresh
  supersession. (#313)
- Record the production HOB/PremierDraft metadata snapshot audit evidence from the #319 producer run; retain the gzip payload locally for publication. (#319)
- Publish the first production HOB/PremierDraft metadata-only profile snapshot through content-addressed website assets. (#320)
- Complete the production hosting marker add/fetch/remove verification lifecycle. (#320)
- Add deterministic `generate-profile-refresh-batch` generation from staged
  refresh plans with isolated environment outcomes, privacy-safe reports, and
  no-network, no-publication execution. (#307)
- Adopt the master-only Cloudflare website static-asset contract for hosted
  profiles: production and development paths share complete website
  deployments, validated digest-addressed objects, explicit cache and
  retention/legal-erasure boundaries, and a two-merge smoke check. Hosting
  remains independent of stable releases, native releases, PyPI, Homebrew, and
  application startup. (#285)
- Add `execute-profile-refresh` to stage portable, content-addressed profile
  inputs from strict plans with bounded cache reuse, offline replay, and
  privacy-safe execution authorities. (#290)
- Add deterministic profile-generation stage selection from staged ratings and
  public-draft availability with immutable thresholds and privacy-safe records.
  (#301)
- Add deterministic single-environment profile generation from staged inputs with publication eligibility only after existing schema, identity, size, and checksum validation, plus affected-card diagnostics, valid metadata fallback, and bounded failure records without partial artifacts. (#304)

- Tighten agent skill guidance: single full-length waits for delegated
  implementation slices, size-based implementation readiness with board-time
  epic decomposition, and numbered acceptance-criteria issue templates.
- Add format-scoped public-draft acquisition with deterministic row reporting,
  verified cache and offline reuse, stale fallback, and independent three-source
  failure handling for profile-build bundles. (#296)
- Add optional format-scoped 17Lands ratings acquisition with deterministic
  sample reporting, bounded cache reuse, offline support, stale fallback, and
  metadata-only failure recovery. (#295)
- Add set-scoped card-metadata acquisition with deterministic source records,
  bounded cache reuse, stale fallback, and metadata-only profile-build bundles.
  (#292)
- Add bounded, content-aware profile-input caching with strict canonical
  records, verified offline reuse, deterministic retention, and privacy-safe
  outcomes. (#288)
- Add deterministic `plan-profile-refresh` dry runs with explicit Arena
  lifecycle metadata, 17Lands expansion discovery, bounded selections,
  canonical plans, diagnostics, and atomic plan output. (#283)
- Reduce GitHub issue and project API usage with centralized authenticated I/O,
  explicit call budgets, batched ProjectV2 mutations, and single-pass
  verification.
- Expand the GitHub issue workflow with implementation size and orchestration-risk
  classification plus approval-gated epic decomposition and dependency linking.
- Add issue-226's remote set-profile manifest/client workflow with
  offline-first cached loading, explicit live/manual refresh, validation,
  last-good recovery, and compact maturity/outcome status; discovery, scheduling,
  backfill, and publication automation remain owned by #227; hosting is provided
  by #285. (#226)
- Fix `generate-profile --format quickdraft` to accept pinned ratings caches
  with `QuickDraft` metadata in any casing while preserving normalized profile
  identity.
- Add the producer-side `generate-profile` workflow for staged metadata, early,
  and mature set-profile artifacts with pinned inputs, validation, atomic
  publication, deterministic checksums, and privacy-safe aggregate output.
  (#274)
- Add a deterministic, provenance-preserving offline reader for public CSV dumps with checksum verification and privacy-safe reports. (#272)
- Route shared 17Lands draft-row ingestion through the provenance-preserving structure-target builder. (#272)
- Extend bounded whole-package deck ranking with profile-aware semantic and
  empirical package terms, confidence- and maturity-bounded evidence, generic
  no-profile fallback, and frozen HOB draw-second regressions and
  counterfactuals. (#269)

- Add bounded deterministic whole-package beam search and local improvement to
  deck spell selection, while preserving deck, splash, mana, pip, and
  constraint-relaxation invariants. (#268)

- Route validated pre-pick scoring context through live, recovery, accountless, replay, backtest, benchmark, and audit workflows with recommendation/audit evidence parity. (#250)
- Define immutable pre-pick scoring context with deterministic profile provenance and pair-theme annotations. (#251)
- Add bounded contextual pick-score terms for projected role need, late
  urgency, semantic package support, redundancy, unsupported payoffs, and
  fixing, with material explanations and audit evidence. (#252)
- Shrink contextual pair and locked pair-card performance toward neutral/global
  priors using bounded profile and rating sample evidence. (#253)
- Add a development-only reproducible card corpus workflow with pinned Scryfall,
  current and legacy Arena mapping inputs, MTGJSON inputs, deterministic
  normalized artifacts, and coverage reports for offline semantic-analysis work.
- Extend card metadata with normalized face semantics, source-aware augmentation, and schema-4 offline cache migration.
- Add a typed, deterministic Limited semantic-role classifier with multi-valued
  assignments, effective-removal/threshold/mana parameters, canonical keywords
  and textual power support, reviewed overrides, and actionable unknown reports.
- Compile exact-set profiles with shared stable identities, atomic publication,
  deterministic duplicate handling, conservative unknown omission, and
  version-checked resolution; document the workflow. (#220)
- Add a versioned, deeply immutable local set-profile boundary with strict
  sparse empirical sections, semantic-role compatibility, and non-raising
  maturity-aware fallback loading. (#221)
- Add a deterministic immutable pool role ledger with explicit pre-pick
  projection and completed-pool modes, stage urgency, profile targets, and
  normalized interaction/package evidence. (#222)

## [0.3.1] - 2026-08-28

- Fix stable release startup and Linux validation with valid workflow syntax, permissions, and Qt runtime dependencies.
- Package unsigned macOS native bundles as Finder-native compressed DMG images with an Applications shortcut.
- Ignore late TUI session worker updates once Textual shutdown begins.
- Link website download buttons directly to versioned native assets, show the release version, and validate website output in stable releases.

## [0.3.0] - 2026-08-28

- Automatically open Deck Build and build the completed draft after the final pick.
- Add a larger, borderless overlay for the two product screenshots.
- Add a persisted toggle for following system text scaling in the desktop Settings, with effective scale feedback.
- Show desktop display-preference autosave status in the bottom status bar.
- Keep Backtest navigation hidden by default, with a persisted Settings visibility toggle.
- Show the latest successful card-data update time in Settings, with a clear never-updated state.
- Make manual ratings refresh bypass ready/cache short-circuits, expose download progress in Settings, and show the visible ratings refresh time.

- Replace the README and website screenshots with current GUI views for live picks and suggested decks.

- Expand the About dialog with author attribution, MIT License details, and website/GitHub links.

- Expand the wide build bench to show multiple rows while preserving the main deck and selected-card layouts.

- Widen the Live Draft card details and enlarge its focused card preview for
  more readable card imagery and metadata while resizing.

- Improve Settings toggles with high-contrast checked, unchecked, disabled,
  and focus states.

- Replace recent-pick click-modal previews with delayed, bounded hover previews.

- Fetch uncached recommendation card thumbnails in the background as each
  pick is published, without blocking recommendation selection.

- Restyle desktop buttons and dropdown selectors with dimensional Draft Omen
  controls, and move About and Privacy actions into the navigation rail.

- Make `draftomen` launch the live PySide6/QML GUI by default, move the
  terminal workflow to `draftomen-tui`, and keep deterministic mockup launches
  explicit.

- Add a static Draft Omen website with product overview, docs, downloads, and privacy details.

- Add an accessible About dialog with runtime version, project information, and website link.

- Add a Privacy dialog explaining that all user data remains on the user's computer.

- Guide users through enabling Arena Detailed Logs when no draft or readable Player.log is available.

- Renamed the project, Python package, CLI, GUI commands, and release artifacts to Draft Omen and `draftomen`.

- Maintain changelog-backed development updates and stable GitHub release notes.

