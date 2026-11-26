"""Reconstruct archived HTML snapshots for offline parser regression tests."""

from bs4 import BeautifulSoup


def _compose_captured_profile_html(cards: object, fallback_html: str) -> str:
    """Preserve the final page and merge in cards lost to LinkedIn virtualization.

    The final DOM can contain useful content that is not covered by the known
    profile-card ID prefixes (including unclassified sections and raw text).
    On skills detail pages it can also merge captured entity-collection items.
    Never replace that document with a whitelist of captured cards. Instead,
    retain it as the source of truth, add missing captured nodes in snapshot order,
    and replace an existing node only when the captured snapshot has more text.
    """
    if not isinstance(cards, list):
        return fallback_html

    valid_cards = [card for card in cards if isinstance(card, str) and card.strip()]
    if not valid_cards:
        return fallback_html

    try:
        soup = BeautifulSoup(fallback_html, "lxml")
        main = soup.find("main")
        if main is None:
            container = soup.body if soup.body is not None else soup
            main = soup.new_tag("main", id="workspace")
            container.append(main)

        changed = False
        for card_index, markup in enumerate(valid_cards):
            fragment = BeautifulSoup(markup, "lxml")
            fragment_body = fragment.body
            captured = (
                fragment_body.find(True, recursive=False)
                if fragment_body is not None
                else fragment.find(True)
            )
            if captured is None:
                continue

            card_id = captured.get("id")
            component_key = captured.get("componentkey")
            if isinstance(component_key, str) and component_key:
                existing = soup.find(None, attrs={"componentkey": component_key})
                # Keep detail-page entity items inside LazyColumn so the existing
                # skills parser discovers them through its normal selection path.
                destination = soup.select_one('[data-component-type="LazyColumn"]') or main
            elif isinstance(card_id, str) and card_id:
                existing = soup.find(id=card_id)
                destination = main
            else:
                continue

            if existing is None:
                inserted = False
                if isinstance(component_key, str) and component_key:
                    # Retain the original detail-list order when an earlier card
                    # was virtualized away but a later card remains in the final DOM.
                    for later_markup in valid_cards[card_index + 1 :]:
                        later_fragment = BeautifulSoup(later_markup, "lxml")
                        later_node = later_fragment.find(None, attrs={"componentkey": True})
                        later_key = later_node.get("componentkey") if later_node else None
                        if isinstance(later_key, str) and later_key:
                            later_existing = soup.find(None, attrs={"componentkey": later_key})
                            if later_existing is not None:
                                later_existing.insert_before(captured)
                                inserted = True
                                break
                if not inserted:
                    destination.append(captured)
                changed = True
                continue

            # Use text length as a conservative richness check. Equal/shorter
            # snapshots never replace content from the final DOM.
            captured_text = captured.get_text(" ", strip=True)
            existing_text = existing.get_text(" ", strip=True)
            if len(captured_text) > len(existing_text):
                existing.replace_with(captured)
                changed = True

        # Returning the original bytes when no merge was needed avoids needless
        # serialization differences and preserves the exact final-page capture.
        return str(soup) if changed else fallback_html
    except Exception:
        # A malformed fragment must not make the primary page capture unusable.
        return fallback_html
