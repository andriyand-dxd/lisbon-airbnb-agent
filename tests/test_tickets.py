from decimal import Decimal

from lisbon_agent.tickets import load_tickets

# Made-up rows: no real guest data in the repository.
HEADER = (
    "ticket_id,opened_at,reservation_id,guest_name,guest_language,original_listing_id,"
    "original_listing_title,neighborhood,property_type,bedrooms,party_size,check_in_date,"
    "check_out_date,nightly_price,total_paid,host_id,host_cancelled_at,host_last_reply_at,"
    "guest_requested,guest_message,expected_outcome\n"
)
ROWS = (
    "T-1,2026-11-16T13:00:00Z,R-1,Test Guest,en,LST-1,Flat,Alfama,Entire apartment,1,2,"
    "2026-11-16,2026-11-20,120.00,432.00,H-1,2026-11-16T08:00:00Z,,refund,"
    "\"Promo code booking, refund what we paid.\",refund\n"
    "T-2,2026-11-16T14:00:00Z,R-2,Other Guest,pt,LST-2,Studio,Baixa,Entire studio,0,1,"
    "2026-11-16,2026-11-19,110.00,330.00,H-2,,,rebooking,Lockbox empty.,rebooking\n"
)


def test_load_tickets(tmp_path):
    path = tmp_path / "tickets.csv"
    path.write_text(HEADER + ROWS, encoding="utf-8")

    first, second = load_tickets(path)

    assert first.nights == 4
    assert first.refund_cap == Decimal("432.00")  # promo: below 120 x 4 = 480
    assert second.price_ceiling == Decimal("132.00")
    assert second.host_cancelled_at is None
    assert not hasattr(first, "expected_outcome")
