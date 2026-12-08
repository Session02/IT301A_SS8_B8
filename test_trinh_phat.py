"""5 test cho Player (chạy: pytest -q)."""
import random

from trinh_phat import Player


def make_player(*codes):
    player = Player()
    for code in codes:
        player.add_last(code)
    return player


def test_phat_tu_dau_tien_va_lui_ve_bai_truoc_dung_chieu():
    player = make_player("ZM001", "ZM002", "ZM003")
    assert player.play_first() == "Đang phát: ZM001"
    assert player.next_song() == "Đang phát: ZM002"
    assert player.prev_song() == "Đang phát: ZM001"      # lùi theo prev, không nhảy sang ZM003
    assert player.current is player.head


def test_o_bai_cuoi_giu_nguyen_bai_dang_phat():
    player = make_player("ZM001", "ZM002", "ZM003")
    player.play_first(); player.next_song(); player.next_song()
    for _ in range(3):                                   # bấm nhiều lần vẫn không mất dấu bài
        assert player.next_song() == "Đã ở bài cuối, không thể chuyển tiếp."
        assert player.current is not None and player.current.value == "ZM003"
    assert player.prev_song() == "Đang phát: ZM002"      # sau đó vẫn lùi được


def test_o_bai_dau_giu_nguyen_bai_dang_phat():
    player = make_player("ZM001", "ZM002", "ZM003")
    player.play_first()
    for _ in range(3):
        assert player.prev_song() == "Đã ở bài đầu, không thể lùi."
        assert player.current is not None and player.current.value == "ZM001"
    assert player.next_song() == "Đang phát: ZM002"
    one = make_player("ZM001")                           # danh sách một bài: vừa đầu vừa cuối
    one.play_first()
    assert one.next_song() == "Đã ở bài cuối, không thể chuyển tiếp."
    assert one.prev_song() == "Đã ở bài đầu, không thể lùi."


def test_chua_phat_bai_nao_va_danh_sach_trong():
    fresh = make_player("ZM001", "ZM002")                # có bài nhưng chưa bấm phát
    assert fresh.current is None
    assert fresh.next_song() == "Chưa phát bài nào."
    assert fresh.prev_song() == "Chưa phát bài nào."
    assert fresh.current is None
    empty = Player()
    assert empty.next_song() == "Chưa phát bài nào."
    assert empty.prev_song() == "Chưa phát bài nào."
    assert empty.play_first() == "Danh sách phát đang trống."
    assert empty.current is None


def test_kich_ban_cua_de_va_di_ngau_nhien_giong_mo_hinh_chi_so():
    player = make_player("ZM001", "ZM002", "ZM003")
    lines = [player.play_first(), player.next_song(), player.prev_song(), player.prev_song(),
             player.next_song(), player.next_song(), player.next_song(), player.next_song()]
    assert lines == ["Đang phát: ZM001", "Đang phát: ZM002", "Đang phát: ZM001", "Đã ở bài đầu, không thể lùi.",
                     "Đang phát: ZM002", "Đang phát: ZM003", "Đã ở bài cuối, không thể chuyển tiếp.",
                     "Đã ở bài cuối, không thể chuyển tiếp."]
    random.seed(2)
    for length in range(1, 8):
        codes = [f"ZM{i:03d}" for i in range(length)]
        player = make_player(*codes)
        position = None                                  # mô hình: chỉ số bài đang phát (chỉ dùng trong test)
        for _ in range(500):
            action = random.choice(["first", "next", "prev"])
            if action == "first":
                message = player.play_first(); position = 0
            elif position is None:
                message = getattr(player, action + "_song")()
                assert message == "Chưa phát bài nào."
                continue
            elif action == "next":
                message = player.next_song()
                if position == length - 1:
                    assert message == "Đã ở bài cuối, không thể chuyển tiếp."
                else:
                    position += 1
            else:
                message = player.prev_song()
                if position == 0:
                    assert message == "Đã ở bài đầu, không thể lùi."
                else:
                    position -= 1
            assert player.current is not None and player.current.value == codes[position]
