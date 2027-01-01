from __future__ import annotations

from dataclasses import replace
from types import SimpleNamespace

import pytest

from draftomen.carddb import CardDatabase, CardInfo
from draftomen.config import DECK_BUILDER, PICK_ENGINE
from draftomen.draft_format import DraftFormat, rules_for_format
from draftomen.pickengine import PickEngine
from draftomen.pool_ledger import (
    COMPLETED_POOL,
    PRE_PICK_PROJECTION,
    CreaturePace,
    LedgerStage,
    _likely_projection,
    is_removal_card,
    project_creature_pace,
    evaluate_completed_pool_role_ledger,
    project_pool_role_ledger,
)
from draftomen.semantic_roles import Role
from draftomen.set_profile import (
    PairProfile,
    ProfileMaturity,
    RemovalTarget,
    RoleTarget,
    SampleSummary,
    SetProfile,
    SourceMetadata,
)


def test_canonical_stage_coordinates_and_remaining_boundary() -> None:
    database = _database(_card(1, colors=("W",)))
    final = project_pool_role_ledger(
        pool_before_pick=(1,),
        pack_number=2,
        pick_number=13,
        global_pick_index=42,
        estimated_remaining_picks=0,
        card_database=database,
    )
    assert final.stage is not None
    assert final.stage.global_pick_index == 42
    assert final.remaining_picks == 0

    with pytest.raises(ValueError, match="global_pick_index"):
        project_pool_role_ledger(
            pool_before_pick=(1,),
            pack_number=2,
            pick_number=13,
            global_pick_index=41,
            estimated_remaining_picks=1,
            card_database=database,
        )


@pytest.mark.parametrize("draft_format", list(DraftFormat))
def test_ledger_uses_format_rules_for_logical_picks_and_card_totals(
    draft_format: DraftFormat,
) -> None:
    rules = rules_for_format(draft_format=draft_format)
    ledger = project_pool_role_ledger(
        pool_before_pick=(1, 1),
        pack_number=rules.pack_count - 1,
        pick_number=rules.picks_per_pack - 1,
        global_pick_index=rules.total_picks,
        estimated_remaining_picks=0,
        card_database=_database(_card(1, colors=("W",))),
        draft_rules=rules,
    )
    assert ledger.stage is not None
    assert ledger.stage.total_picks == rules.total_picks
    assert ledger.stage.total_cards == rules.total_cards
    assert ledger.remaining_picks == 0


def test_projection_selects_a_bounded_deck_shape() -> None:
    cards = tuple(_card(index, colors=("W",)) for index in range(1, 25))
    ledger = project_pool_role_ledger(
        pool_before_pick=tuple(range(1, 25)),
        pack_number=0,
        pick_number=4,
        global_pick_index=5,
        estimated_remaining_picks=37,
        card_database=_database(*cards),
    )

    assert ledger.pool_size == 24
    assert ledger.playable_count == 23
    assert ledger.cut_count == 1

def test_projection_enforces_creature_and_expensive_caps_during_quotas() -> None:
    cards = (
        *(
            _card(index, colors=("W",), mana_value=2)
            for index in range(1, 6)
        ),
        *(
            _card(index, colors=("W",), mana_value=6)
            for index in range(6, 18)
        ),
        *(
            _card(index, colors=("W",), mana_value=3)
            for index in range(18, 27)
        ),
        *(
            _card(index, colors=(), mana_value=3, types=("Artifact",))
            for index in range(27, 33)
        ),
    )
    database = _database(*cards)
    projected = _likely_projection(
        pool_grp_ids=tuple(range(1, 33)),
        card_database=database,
        set_profile=None,
        pair="WU",
        ratings_data=_ProjectionRatings(high_rating_grp_ids=frozenset(range(6, 18))),
    )
    projected_cards = tuple(database.lookup(grp_id=grp_id) for grp_id in projected)

    assert len(projected) == DECK_BUILDER.target_spell_count
    assert sum(any("Creature" in type_line for type_line in card.types) for card in projected_cards) >= DECK_BUILDER.creature_floor
    assert sum(any("Creature" in type_line for type_line in card.types) for card in projected_cards) <= DECK_BUILDER.creature_ceiling
    assert sum(
        card.mana_value is not None
        and card.mana_value >= DECK_BUILDER.expensive_spell_mana_value
        for card in projected_cards
    ) <= DECK_BUILDER.maximum_expensive_spells


def test_projection_excludes_nonbasic_lands_with_mixed_sources_outside_pair() -> None:
    spells = tuple(_card(index, colors=("W",)) for index in range(1, 24))
    rg_only_land = _land_card(
        24,
        colors=("R", "G"),
        produced_mana=("R", "G"),
    )
    wr_split_dual = _land_card(
        25,
        colors=("W", "R"),
        produced_mana=("W", "R"),
    )
    wu_dual = _land_card(
        26,
        colors=("W", "U"),
        produced_mana=("W", "U"),
    )
    database = _database(*spells, rg_only_land, wr_split_dual, wu_dual)

    projected = _likely_projection(
        pool_grp_ids=tuple(range(1, 27)),
        card_database=database,
        set_profile=None,
        pair="WU",
        ratings_data=None,
    )

    assert len(projected) == DECK_BUILDER.target_spell_count + 1
    assert 24 not in projected
    assert 25 not in projected
    assert 26 in projected



def test_pre_pick_projection_is_deterministic_and_completed_mode_has_no_stage() -> None:
    database = _database(_card(1, colors=("W",)))
    projected = project_pool_role_ledger(
        pool_before_pick=(1, 1),
        pack_number=0,
        pick_number=4,
        global_pick_index=5,
        estimated_remaining_picks=40,
        card_database=database,
    )
    repeated = project_pool_role_ledger(
        pool_before_pick=(1, 1),
        pack_number=0,
        pick_number=4,
        global_pick_index=5,
        estimated_remaining_picks=40,
        card_database=database,
    )
    completed = evaluate_completed_pool_role_ledger(
        final_pool=(1, 1),
        card_database=database,
    )

    assert projected.mode is PRE_PICK_PROJECTION
    assert projected.stage is not None
    assert projected.pool_size == 2
    assert projected.unique_card_count == 1
    assert projected.profile_fingerprint is None
    assert projected.to_json()["profile_fingerprint"] is None
    assert projected.to_json() == repeated.to_json()
    assert completed.mode is COMPLETED_POOL
    assert completed.stage is None
    assert completed.remaining_picks is None
    assert completed.profile_fingerprint is None


def test_missing_role_urgency_is_monotone_and_preferred_target_removes_late_bonus() -> None:
    database = _database(
        _card(1, colors=("W",)),
        _card(
            2,
            colors=("U",),
            oracle_text="When this creature enters the battlefield, draw a card.",
        ),
    )
    profile = _profile(
        pair=PairProfile(pair="WU", role_targets=(RoleTarget(Role.DRAW, 1),)),
    )
    early = project_pool_role_ledger(
        pool_before_pick=(1,),
        pack_number=0,
        pick_number=4,
        global_pick_index=5,
        estimated_remaining_picks=37,
        card_database=database,
        set_profile=profile,
        likely_pair="WU",
    )
    late = project_pool_role_ledger(
        pool_before_pick=(1,),
        pack_number=2,
        pick_number=6,
        global_pick_index=35,
        estimated_remaining_picks=7,
        card_database=database,
        set_profile=profile,
        likely_pair="WU",
    )
    met = project_pool_role_ledger(
        pool_before_pick=(1, 2),
        pack_number=2,
        pick_number=6,
        global_pick_index=35,
        estimated_remaining_picks=7,
        card_database=database,
        set_profile=profile,
        likely_pair="WU",
    )

    assert early.urgency < late.urgency
    assert late.urgency > 0
    assert met.urgency == 0


def test_removal_subtypes_stay_distinct_and_saturate() -> None:
    oracle_text = {
        1: "Destroy target creature.",
        2: "This spell deals 3 damage to target creature.",
        3: "Enchanted creature can't attack or block and its activated abilities can't be activated.",
        4: "Destroy target creature if it has power 4 or greater.",
        5: "Return target creature to its owner's hand.",
        6: "Tap target creature. It doesn't untap during its controller's next untap step.",
        7: "Exile target creature.",
    }
    ledger = evaluate_completed_pool_role_ledger(
        final_pool=tuple(range(1, 8)),
        card_database=_database(
            *(
                _card(index, colors=("W",), oracle_text=text)
                for index, text in oracle_text.items()
            )
        ),
    )

    roles = dict(ledger.role_counts)
    contributions = dict(ledger.removal_by_kind)
    assert roles["hard_removal"] >= 3
    assert roles["damage_removal"] == 1
    assert roles["disabling_removal"] >= 1
    assert roles["conditional_removal"] == 1
    assert roles["bounce"] == 1
    assert roles["temporary_tap"] == 1
    assert contributions["destroy"] > contributions["damage"]
    assert contributions["damage"] > 0
    assert contributions["disable"] > 0
    assert contributions["conditional"] > 0
    assert contributions["bounce"] > 0
    assert contributions["temporary"] > 0
    assert contributions["exile"] > 0
    assert ledger.effective_removal == pytest.approx(sum(contributions.values()))
    assert ledger.effective_removal > 1.0
    assert ledger.removal_saturation == 1.0
    assert all(0.0 <= value <= 1.0 for _, value in ledger.removal_saturation_by_kind)


def test_tap_target_uses_temporary_bucket_and_profile_confidence() -> None:
    profile = _profile(
        pair=PairProfile(
            pair="WU",
            removal_targets=(RemovalTarget(kind="tap", value=0.1),),
        ),
    )
    ledger = evaluate_completed_pool_role_ledger(
        final_pool=(1,),
        card_database=_database(
            _card(
                1,
                colors=("W",),
                oracle_text="Tap target creature. It doesn't untap during its controller's next untap step.",
            )
        ),
        set_profile=profile,
        likely_pair="WU",
    )

    coverage = ledger.target_coverage_map["removal:tap"]
    assert coverage.count == ledger.removal_by_kind[-1][1]
    assert coverage.count > 0
    assert coverage.saturation == 1.0
    assert coverage.deficit == 0.0
    assert coverage.confidence == profile.confidence



def test_fixing_count_excludes_token_mana_and_colorless_lands() -> None:
    token_land = replace(
        _land_card(1, colors=(), produced_mana=tuple("WUBRG")),
        oracle_text='{T}: Add {C}.\n{5}: Create a token with "{T}: Add one mana of any color."',
    )
    dual = replace(
        _land_card(2, colors=(), produced_mana=("U", "G")),
        oracle_text="{T}: Add {U} or {G}.",
    )
    colorless = replace(
        _land_card(3, colors=(), produced_mana=("C",)),
        oracle_text="{T}: Add {C}.",
    )
    ledger = evaluate_completed_pool_role_ledger(
        final_pool=(1, 1, 2, 3), card_database=_database(token_land, dual, colorless)
    )

    assert ledger.fixing_count == 1


def test_cut_count_excludes_projected_nonbasic_lands() -> None:
    cards = tuple(_card(index, colors=("W",)) for index in range(1, 24))
    land = _land_card(24, colors=("W",))
    ledger = project_pool_role_ledger(
        pool_before_pick=tuple(range(1, 25)),
        pack_number=0,
        pick_number=4,
        global_pick_index=5,
        estimated_remaining_picks=37,
        card_database=_database(*cards, land),
    )

    assert ledger.pool_size == 24
    assert ledger.playable_count == 23
    assert ledger.cut_count == 0


def test_unsupported_payoff_is_not_counted_as_supported_package() -> None:
    ledger = evaluate_completed_pool_role_ledger(
        final_pool=(1,),
        card_database=_database(
            _card(
                1,
                colors=("W",),
                oracle_text="For each creature you control, creatures you control get +1/+1.",
            )
        ),
    )

    assert dict(ledger.payoff_counts)["go_wide"] == 1
    assert dict(ledger.supported_payoff_counts)["go_wide"] == 0
    assert dict(ledger.unsupported_payoff_counts)["go_wide"] == 1
    assert dict(ledger.package_density)["go_wide"] == 0

    serialized = ledger.to_json()
    assert serialized["profile_fingerprint"] is None
    assert serialized["fixing_count"] == ledger.fixing_count
    assert serialized["card_advantage_count"] == ledger.card_advantage_count
    for field_name in (
        "enabler_counts",
        "payoff_counts",
        "supported_payoff_counts",
        "unsupported_payoff_counts",
        "target_deficit",
        "target_saturation",
        "target_confidence",
        "target_diminishing_returns",
    ):
        assert serialized[field_name] == [
            list(item) for item in getattr(ledger, field_name)
        ]


def test_legacy_profile_roles_do_not_change_ledger_role_counts() -> None:
    card = _card(
        1,
        colors=("W",),
        oracle_text="When this creature enters the battlefield, draw a card.",
    )
    database = _database(card)
    profile = _profile(
        pair=PairProfile(pair="WU", role_targets=(RoleTarget(Role.DRAW, 1),)),
    )
    legacy_profile = _legacy_profile_with_role(
        profile=profile,
        card_key="arena_id:1",
        card_name=card.name,
        role="go_wide_enabler",
    )
    clean_ledger = evaluate_completed_pool_role_ledger(
        final_pool=(1,),
        card_database=database,
        set_profile=profile,
        likely_pair="WU",
    )
    legacy_ledger = evaluate_completed_pool_role_ledger(
        final_pool=(1,),
        card_database=database,
        set_profile=legacy_profile,
        likely_pair="WU",
    )

    assert dict(clean_ledger.role_counts) == dict(legacy_ledger.role_counts)
    assert dict(clean_ledger.role_counts)["draw"] == 1
    assert "go_wide_enabler" not in dict(legacy_ledger.role_counts)

def test_pick_contextual_terms_are_stage_aware_and_saturate_at_target() -> None:
    profile = _profile(
        pair=PairProfile(pair="WU", role_targets=(RoleTarget(Role.DRAW, 1),)),
    )
    database = _database(
        _card(1, colors=("W",)),
        _card(
            2,
            colors=("U",),
            oracle_text="When this creature enters the battlefield, draw a card.",
        ),
    )
    # Creature pace would add its own reason to the rationale checked below.
    engine = PickEngine(
        set_profile=profile,
        config=replace(PICK_ENGINE, creature_pace_enabled=False),
    )

    early = engine.score_pack(
        offered_grp_ids=(2,),
        card_database=database,
        pool_grp_ids=(1,),
        pack_number=0,
        pick_number=4,
        global_pick_index=5,
        estimated_remaining_picks=37,
    ).cards[0]
    late = engine.score_pack(
        offered_grp_ids=(2,),
        card_database=database,
        pool_grp_ids=(1,),
        pack_number=2,
        pick_number=6,
        global_pick_index=35,
        estimated_remaining_picks=7,
    ).cards[0]
    met = engine.score_pack(
        offered_grp_ids=(2,),
        card_database=database,
        pool_grp_ids=(1, 2),
        pack_number=2,
        pick_number=6,
        global_pick_index=35,
        estimated_remaining_picks=7,
    ).cards[0]

    assert (
        0
        < early.contextual_breakdown.role
        < late.contextual_breakdown.role
        <= 2.5
    )
    assert 0 < early.contextual_breakdown.urgency < late.contextual_breakdown.urgency
    assert early.contextual_evidence
    assert met.contextual_breakdown.role == 0
    assert met.contextual_breakdown.urgency == 0
    assert met.contextual_breakdown.redundancy < 0
    assert any("redundancy pressure" in item for item in met.contextual_evidence)
    rationale = met.rationale
    assert tuple(reason.kind for reason in rationale.reasons) == (
        "rating",
        "color",
        "redundancy",
    )
    assert rationale.reasons[-1].evidence == "redundancy pressure for draw"




def _profile(*, pair: PairProfile | None = None) -> SetProfile:
    return SetProfile(
        set_code="TST",
        event_format="quickdraft",
        profile_version="test-1",
        generated_at="1970-01-01T00:00:00+00:00",
        source=SourceMetadata(provider="test"),
        maturity=ProfileMaturity.EARLY if pair is not None else ProfileMaturity.GENERIC,
        samples=(
            SampleSummary(total=1, by_pair=((pair.pair, 1),))
            if pair is not None
            else None
        ),
        confidence=0.5,
        pairs=() if pair is None else (pair,),
    )


def _legacy_profile_with_role(
    *,
    profile: SetProfile,
    card_key: str,
    card_name: str,
    role: str,
) -> SetProfile:
    payload = profile.to_json()
    payload["schema_version"] = 3
    payload["enhancement_status"] = "not-enhanced"
    payload["role_profile"] = {
        "cards": [
            {
                "card_name": card_name,
                "key": card_key,
                "roles": [
                    {
                        "confidence": 1.0,
                        "evidence": ["oracle_text"],
                        "provenance": ["historical"],
                        "role": role,
                    }
                ],
            }
        ],
        "classifier_version": "1.5",
        "profile_schema_version": 2,
        "role_schema_version": 6,
        "schema_version": 2,
        "set_code": profile.set_code,
    }
    return SetProfile.from_json(payload)


class _ProjectionRatings:
    def __init__(self, *, high_rating_grp_ids: frozenset[int]) -> None:
        self._high_rating_grp_ids = high_rating_grp_ids

    def rating_for(self, *, grp_id: int) -> SimpleNamespace:
        return SimpleNamespace(
            gih_win_rate=0.9 if grp_id in self._high_rating_grp_ids else 0.5
        )


def _database(*cards: CardInfo) -> CardDatabase:
    return CardDatabase(cards={card.grp_id: card for card in cards})


def _card(
    grp_id: int,
    *,
    colors: tuple[str, ...],
    mana_value: float | None = 2,
    types: tuple[str, ...] = ("Creature",),
    oracle_text: str | None = None,
) -> CardInfo:
    return CardInfo(
        grp_id=grp_id,
        arena_id=grp_id,
        name=f"Card {grp_id}",
        colors=colors,
        mana_value=mana_value,
        rarity="common",
        types=types,
        oracle_text=oracle_text,
        set_code="TST",
    )


def _land_card(
    grp_id: int,
    *,
    colors: tuple[str, ...],
    produced_mana: tuple[str, ...] = (),
) -> CardInfo:
    return CardInfo(
        grp_id=grp_id,
        arena_id=grp_id,
        name=f"Land {grp_id}",
        colors=colors,
        mana_value=None,
        rarity="common",
        types=("Land",),
        produced_mana=produced_mana,
        set_code="TST",
    )


@pytest.mark.parametrize(
    ("picks_per_pack", "pack_number", "pick_number", "global_pick_index"),
    ((13, 1, 12, 26), (14, 2, 13, 42), (15, 1, 14, 30)),
)
def test_ledger_stage_accepts_the_last_pick_of_each_pack_size(
    picks_per_pack: int,
    pack_number: int,
    pick_number: int,
    global_pick_index: int,
) -> None:
    stage = LedgerStage(
        pack_number=pack_number,
        pick_number=pick_number,
        global_pick_index=global_pick_index,
        estimated_remaining_picks=3 * picks_per_pack - global_pick_index,
        picks_per_pack=picks_per_pack,
    )

    assert stage.total_picks == 3 * picks_per_pack


def test_ledger_stage_rejects_a_pick_beyond_its_pack_size() -> None:
    with pytest.raises(ValueError, match="within a 14-pick pack"):
        LedgerStage(
            pack_number=0,
            pick_number=14,
            global_pick_index=15,
            estimated_remaining_picks=27,
        )



def test_ledger_accepts_three_color_likely_pair_with_generic_targets() -> None:
    profile = _profile(
        pair=PairProfile(pair="WU", role_targets=(RoleTarget(Role.DRAW, 1),)),
    )
    database = _database(
        _card(1, colors=("W",)),
        _card(2, colors=("U",)),
        _card(3, colors=("B",)),
    )

    ledger = evaluate_completed_pool_role_ledger(
        final_pool=(1, 2, 3),
        card_database=database,
        set_profile=profile,
        likely_pair="WUB",
    )

    assert ledger.likely_pair == "WUB"
    assert all(item.confidence < 1.0 for item in ledger.target_coverage)


def test_ledger_rejects_unknown_likely_pair() -> None:
    database = _database(_card(1, colors=("W",)))

    with pytest.raises(ValueError):
        evaluate_completed_pool_role_ledger(
            final_pool=(1,),
            card_database=database,
            set_profile=None,
            likely_pair="WUBR",
        )


def test_project_creature_pace_scales_count_to_the_full_draft() -> None:
    pace = project_creature_pace(
        creature_count=6,
        picks_made=14,
        total_picks=42,
        target_floor=15,
        target_ceiling=17,
    )

    assert pace == CreaturePace(projected=18, target_floor=15, target_ceiling=17)


def test_project_creature_pace_has_no_projection_before_first_pick() -> None:
    pace = project_creature_pace(
        creature_count=0,
        picks_made=0,
        total_picks=42,
        target_floor=15,
        target_ceiling=17,
    )

    assert pace.projected is None


def _removal_probe(*, oracle_text: str) -> CardInfo:
    return CardInfo(
        grp_id=1,
        name="Probe",
        colors=("W",),
        mana_value=2.0,
        rarity="common",
        types=("Instant",),
        oracle_text=oracle_text,
        type_line="Instant",
    )


def test_is_removal_card_counts_removal_and_skips_non_removal() -> None:
    assert is_removal_card(
        card=_removal_probe(oracle_text="Destroy target creature.")
    )
    assert not is_removal_card(card=_removal_probe(oracle_text="Draw a card."))


def test_is_removal_card_ignores_temporary_tapper() -> None:
    tapper = _removal_probe(
        oracle_text=(
            "Tap target creature an opponent controls. It doesn't untap "
            "during its controller's next untap step."
        )
    )

    assert not is_removal_card(card=tapper)


def test_is_removal_card_counts_permanent_disabling_removal() -> None:
    pacifism = _removal_probe(
        oracle_text=(
            "Enchant creature an opponent controls. "
            "Enchanted creature can't attack or block."
        )
    )

    assert is_removal_card(card=pacifism)

