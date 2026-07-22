import streamlit as st
import random

# --- ตั้งค่าหน้าจอ Streamlit ---
st.set_page_config(page_title="Card Game Hotseat", page_icon="🃏", layout="centered")

# --- คลาสจัดการเด็คการ์ด ---
class Deck:
    def __init__(self):
        if 'cards' not in st.session_state:
            self.reset_deck()

    def reset_deck(self):
        deck_composition = [
            ("โจมตี 1 หน่วย", 6),
            ("โจมตี 2 หน่วย", 5),
            ("โจมตี 3 หน่วย", 4),
            ("ป้องกันทุกอย่าง", 12),
            ("โจมตีผู้เล่นทุกคน 1 หน่วย", 5),
            ("ฮีล 2 หน่วย", 4),
            ("ฮีล 5 หน่วย", 4),
            ("ทุกคนทิ้งการ์ด 1 ใบ", 2),
            ("สลับมือกับผู้เล่น 1 คน", 2),
            ("ดึงการ์ดจากผู้เล่น 1 คน", 2),
            ("จั่วการ์ด 2 ใบ", 2),
            ("แบน Active ผู้เล่น 1 คน 1 เทิร์น", 2),
            ("ผู้เล่น 1 คน ไม่สามารถโจมตีได้ 1 เทิร์น", 2),
            ("Joker (สลับอาชีพทั้งหมด)", 1)
        ]
        cards = []
        for name, count in deck_composition:
            for _ in range(count):
                cards.append(name)
        random.shuffle(cards)
        st.session_state.deck = cards
        st.session_state.discard_pile = []
        st.session_state.joker_used = False

    def draw(self):
        if not st.session_state.deck:
            if not st.session_state.discard_pile:
                return None
            st.session_state.deck = st.session_state.discard_pile.copy()
            st.session_state.discard_pile = []
            random.shuffle(st.session_state.deck)
        
        card = st.session_state.deck.pop(0)
        if "Joker" in card and st.session_state.joker_used:
            return self.draw()
        return card

    def discard(self, card):
        if "Joker" in card:
            st.session_state.joker_used = True
        st.session_state.discard_pile.append(card)

# --- โครงสร้างข้อมูลผู้เล่นใน Session State ---
def init_game(names):
    jobs = ["ไวกิ้ง", "นักบวช", "นินจา", "นักฆ่า", "คนบ้า", "นักมายากล"]
    random.shuffle(jobs)
    
    players = []
    num_p = len(names)
    init_draw = 1 if num_p == 2 else (2 if num_p == 3 else 3)
    
    deck_obj = Deck()
    
    for i, name in enumerate(names):
        job = jobs[i]
        max_hp = 13 if job == "ไวกิ้ง" else 10
        hand = []
        for _ in range(init_draw):
            c = deck_obj.draw()
            if c: hand.append(c)
            
        players.append({
            "name": name,
            "job": job,
            "max_hp": max_hp,
            "hp": max_hp,
            "hand": hand,
            "bleeding": 0,
            "banned_active": 0,
            "cant_attack": 0,
            "assassin_no_defense": False,
            "assassin_bonus_atk": 0,
            "used_active": False
        })
    
    st.session_state.players = players
    st.session_state.current_turn_idx = 0
    st.session_state.actions_left = 3
    st.session_state.game_started = True
    st.session_state.logs = ["🎮 เริ่มต้นเกมการ์ดเรียบร้อย!"]

def get_attack_bonus(player):
    if player["job"] == "ไวกิ้ง":
        lost = player["max_hp"] - player["hp"]
        return lost // 2
    return 0

# --- หน้าจอหลักแอปพลิเคชัน ---
st.title("🃏 บอร์ดเกมการ์ดออนไลน์ (Hotseat UI)")

if 'game_started' not in st.session_state:
    st.session_state.game_started = False

if not st.session_state.game_started:
    st.subheader("⚙️ ตั้งค่าผู้เล่น")
    player_input = st.text_input("กรอกชื่อผู้เล่น (คั่นด้วยจุลภาค เช่น A, B, C)", "Alice, Bob, Charlie")
    if st.button("🚀 เริ่มเกม"):
        names = [n.strip() for n in player_input.split(",") if n.strip()]
        if len(names) >= 2:
            Deck()
            init_game(names)
            st.rerun()
        else:
            st.error("ต้องมีผู้เล่นอย่างน้อย 2 คนขึ้นไป!")
else:
    # เช็คผู้ชนะ
    alive_players = [p for p in st.session_state.players if p["hp"] > 0]
    if len(alive_players) <= 1:
        if len(alive_players) == 1:
            st.success(/f"🏆 ผู้ชนะคือคุณ {alive_players[0]['name']} ({alive_players[0]['job']}) ยินดีด้วยครับ! 🎉")
        else:
            st.error("💀 เกมจบลงด้วยความตายของทุกคน (Draw)")
        if st.button("🔄 เริ่มเกมใหม่"):
            st.session_state.game_started = False
            st.rerun()
        st.stop()

    current_p = st.session_state.players[st.session_state.current_turn_idx]
    
    # ข้ามคนตาย
    if current_p["hp"] <= 0:
        st.session_state.current_turn_idx = (st.session_state.current_turn_idx + 1) % len(st.session_state.players)
        st.session_state.actions_left = 3
        st.rerun()

    # แสดงผลข้อมูลตาปัจจุบัน
    st.markdown(f"### 🔔 ตาของ: **{current_p['name']}** (อาชีพ: **{current_p['job']}**)")
    col1, col2, col3 = st.columns(3)
    col1.metric("❤️ HP", f"{current_p['hp']} / {current_p['max_hp']}")
    col2.metric("⚡ Action", f"{st.session_state.actions_left} / 3")
    col3.metric("🎴 การ์ดในมือ", f"{len(current_p['hand'])} ใบ")

    st.divider()

    # --- ส่วนการกระทำ (Actions) ---
    tab1, tab2, tab3, tab4 = st.tabs(["🎴 ใช้การ์ด", "📥 จั่ว / รีมือ", "⚡ สกิลอาชีพ", "👥 สถานะผู้เล่น"])

    deck_manager = Deck()

    with tab1:
        st.subheader("การ์ดในมือของคุณ (แตะปุ่มเพื่อใช้)")
        if not current_p["hand"]:
            st.info("คุณไม่มีการ์ดในมือ")
        else:
            for idx, card in enumerate(current_p["hand"]):
                c_col1, c_col2 = st.columns([3, 1])
                c_col1.write(f"**{idx+1}. {card}**")
                if c_col2.button("ใช้การ์ดนี้", key=f"play_{idx}"):
                    # Logic การใช้การ์ด
                    if "โจมตี" in card and current_p["cant_attack"] > 0:
                        st.warning("❌ คุณติดสถานะห้ามโจมตี!")
                        current_p["hand"].pop(idx)
                        deck_manager.discard(card)
                        st.session_state.actions_left -= 1
                        st.rerun()
                    else:
                        # ดึงการ์ดออกจากมือ
                        used_card = current_p["hand"].pop(idx)
                        st.session_state.logs.insert(0, f"▶️ {current_p['name']} ใช้การ์ด {used_card}")
                        st.session_state.actions_left -= 1
                        st.rerun()

    with tab2:
        st.subheader("จัดการการ์ด")
        if st.button("🎴 จั่วการ์ด 1 ใบ (ใช้ 1 Action)", use_container_width=True):
            if len(current_p["hand"]) >= 5:
                st.warning("❌ ถือการ์ดครบ 5 ใบแล้ว ไม่สามารถจั่วเพิ่มได้")
            else:
                d = deck_manager.draw()
                if d:
                    current_p["hand"].append(d)
                    st.success(f"จั่วได้: {d}")
                    st.session_state.actions_left -= 1
                    st.rerun()

        if st.button("🔄 รีมือ: ทิ้งทั้งหมด จั่วใหม่ 3 ใบ (ใช้ 3 Action และจบเทิร์น)", use_container_width=True):
            if st.session_state.actions_left < 3:
                st.warning("❌ ต้องใช้ 3 Action เต็มเพื่อรีมือ")
            else:
                for c in current_p["hand"]:
                    deck_manager.discard(c)
                current_p["hand"] = []
                for _ in range(3):
                    d = deck_manager.draw()
                    if d: current_p["hand"].append(d)
                st.session_state.actions_left = 0
                st.success("รีมือสำเร็จ จบเทิร์นอัตโนมัติ!")
                st.rerun()

    with tab3:
        st.subheader("สกิล Active อาชีพ (ใช้ 1 ครั้ง/เทิร์น)")
        if current_p["banned_active"] > 0:
            st.error("❌ คุณถูกแบนสกิล Active อยู่ในเทิร์นนี้!")
        elif current_p["used_active"]:
            st.info("คุณใช้สกิลไปแล้วในเทิร์นนี้")
        else:
            job = current_p["job"]
            if job == "ไวกิ้ง":
                if st.button("ฮีล HP 2 หน่วย (ใช้ 1 Action)"):
                    current_p["hp"] = min(current_p["max_hp"], current_p["hp"] + 2)
                    current_p["used_active"] = True
                    st.session_state.actions_left -= 1
                    st.rerun()
            elif job == "นักบวช":
                if st.button("ดึงการ์ดป้องกัน 2 ใบจากกองทิ้ง (ใช้ 3 Action)"):
                    if st.session_state.actions_left >= 3:
                        st.session_state.actions_left -= 3
                        current_p["used_active"] = True
                        st.success("ดึงการ์ดป้องกันสำเร็จ!")
                        st.rerun()
                    else:
                        st.warning("Action ไม่พอ")
            # สามารถเพิ่มปุ่มสกิลอาชีพอื่นๆ ตามต้องการได้ที่นี่ครับ

    with tab4:
        st.subheader("สถานะทุกคนในเกม")
        for p in st.session_state.players:
            status = f"❤️ HP: {p['hp']}/{p['max_hp']} | 🎴 การ์ด: {len(p['hand'])} ใบ" if p['hp'] > 0 else "💀 เสียชีวิต"
            st.write(f"- **{p['name']}** [{p['job']}] -> {status}")

    st.divider()
    if st.button("🛑 จบเทิร์นนี้ทันที", use_container_width=True, type="primary"):
        st.session_state.current_turn_idx = (st.session_state.current_turn_idx + 1) % len(st.session_state.players)
        st.session_state.actions_left = 3
        # รีเซ็ตสถานะรายเทิร์นของคนถัดไป
        next_p = st.session_state.players[st.session_state.current_turn_idx]
        next_p["used_active"] = False
        # เช็ค Bleeding ตอนเริ่มตา
        if next_p["bleeding"] > 0 and next_p["hp"] > 0:
            next_p["hp"] -= 2
            next_p["bleeding"] -= 1
            st.toast(f"🩸 {next_p['name']} โดนพิษ Bleeding ลด 2 HP!")
        st.rerun()
