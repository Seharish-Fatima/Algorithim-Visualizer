import time
import random
import streamlit as st
import matplotlib.pyplot as plt

st.set_page_config(page_title="Algorithm Visualizer", page_icon="🧠", layout="wide")

# ------------------------------
# Branding (Sash-coded)
# ------------------------------
st.title("🧠 Algorithm Visualizer")
st.caption("Watch algorithms fight for their life in real time. Choose your weapon. Tune the chaos. Learn something.")

# ------------------------------
# Complexity Info
# ------------------------------
ALGO_INFO = {
    "Bubble Sort (inefficient but loyal)": {
        "best": "O(n)",
        "avg": "O(n²)",
        "worst": "O(n²)",
        "space": "O(1)",
        "when": "Only when you want to *see* sorting happen, not when you want it done quickly.",
        "roast": "Bubble Sort is the friend who insists they're 'almost there' for 45 minutes."
    },
    "Insertion Sort (quietly competent)": {
        "best": "O(n)",
        "avg": "O(n²)",
        "worst": "O(n²)",
        "space": "O(1)",
        "when": "Great for small arrays or nearly-sorted data. Low-key efficient sometimes.",
        "roast": "Insertion Sort cleans up mess like a mom with a slipper."
    },
    "Merge Sort (built different)": {
        "best": "O(n log n)",
        "avg": "O(n log n)",
        "worst": "O(n log n)",
        "space": "O(n)",
        "when": "When you want consistency + speed. The reliable overachiever.",
        "roast": "Merge Sort doesn’t panic. It delegates."
    },
}

# ------------------------------
# Helpers
# ------------------------------
def plot_array(arr, highlight=None, title=""):
    fig, ax = plt.subplots()
    ax.bar(range(len(arr)), arr)
    ax.set_title(title)
    ax.set_xticks([])
    ax.set_yticks([])
    if highlight:
        for idx in highlight:
            if 0 <= idx < len(arr):
                ax.patches[idx].set_alpha(0.4)
    st.pyplot(fig, clear_figure=True)

def complexity_cards(algo_name):
    info = ALGO_INFO[algo_name]

    st.markdown(
        f"""
        <div style="display:flex; gap:12px; flex-wrap:wrap; margin-bottom:10px;">
          <div style="flex:1; min-width:130px; padding:12px; border-radius:12px; background:rgba(255,255,255,0.06);">
            <div style="font-size:12px; opacity:0.7;">Best</div>
            <div style="font-size:20px; font-weight:700;">{info['best']}</div>
          </div>
          <div style="flex:1; min-width:130px; padding:12px; border-radius:12px; background:rgba(255,255,255,0.06);">
            <div style="font-size:12px; opacity:0.7;">Average</div>
            <div style="font-size:20px; font-weight:700;">{info['avg']}</div>
          </div>
          <div style="flex:1; min-width:130px; padding:12px; border-radius:12px; background:rgba(255,255,255,0.06);">
            <div style="font-size:12px; opacity:0.7;">Worst</div>
            <div style="font-size:20px; font-weight:700;">{info['worst']}</div>
          </div>
          <div style="flex:1; min-width:130px; padding:12px; border-radius:12px; background:rgba(255,255,255,0.06);">
            <div style="font-size:12px; opacity:0.7;">Space</div>
            <div style="font-size:20px; font-weight:700;">{info['space']}</div>
          </div>
        </div>
        <div style="margin-top:8px;">
          <b>When to use:</b> {info['when']}
        </div>
        """,
        unsafe_allow_html=True
    )

def bubble_sort_steps(arr):
    comparisons = 0
    writes = 0
    a = arr[:]
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            comparisons += 1
            yield a, (j, j+1), comparisons, writes
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                writes += 2
                swapped = True
                yield a, (j, j+1), comparisons, writes
        if not swapped:
            break
    yield a, None, comparisons, writes

def insertion_sort_steps(arr):
    comparisons = 0
    writes = 0
    a = arr[:]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        writes += 1  # taking key
        while j >= 0:
            comparisons += 1
            yield a, (j, j+1), comparisons, writes
            if a[j] > key:
                a[j + 1] = a[j]
                writes += 1
                yield a, (j, j+1), comparisons, writes
                j -= 1
            else:
                break
        a[j + 1] = key
        writes += 1
        yield a, (j+1,), comparisons, writes
    yield a, None, comparisons, writes

def merge_sort_steps(arr):
    # We'll animate merges (not every recursive call) to keep it fast and readable.
    comparisons = 0
    writes = 0
    a = arr[:]

    def merge(a, l, m, r):
        nonlocal comparisons, writes
        left = a[l:m+1]
        right = a[m+1:r+1]
        i = j = 0
        k = l

        while i < len(left) and j < len(right):
            comparisons += 1
            yield a, (k,), comparisons, writes
            if left[i] <= right[j]:
                a[k] = left[i]
                writes += 1
                i += 1
            else:
                a[k] = right[j]
                writes += 1
                j += 1
            yield a, (k,), comparisons, writes
            k += 1

        while i < len(left):
            a[k] = left[i]
            writes += 1
            yield a, (k,), comparisons, writes
            i += 1
            k += 1

        while j < len(right):
            a[k] = right[j]
            writes += 1
            yield a, (k,), comparisons, writes
            j += 1
            k += 1

    def merge_sort(a, l, r):
        if l >= r:
            return
        m = (l + r) // 2
        yield from merge_sort(a, l, m)
        yield from merge_sort(a, m+1, r)
        yield from merge(a, l, m, r)

    yield from merge_sort(a, 0, len(a)-1)
    yield a, None, comparisons, writes

def get_generator(algo_name, arr):
    if algo_name.startswith("Bubble"):
        return bubble_sort_steps(arr)
    if algo_name.startswith("Insertion"):
        return insertion_sort_steps(arr)
    return merge_sort_steps(arr)

# ------------------------------
# Sidebar Controls
# ------------------------------
st.sidebar.header("⚙️ Controls")
algo = st.sidebar.selectbox("Pick an algorithm", list(ALGO_INFO.keys()))
size = st.sidebar.slider("Array size", 10, 80, 35, 5)
speed = st.sidebar.slider("Animation speed (seconds per step)", 0.00, 0.20, 0.03, 0.01)
seed = st.sidebar.number_input("Random seed", value=7, step=1)
roast_mode = st.sidebar.toggle("Roast Mode 💅", value=True)

st.sidebar.markdown("---")
mode = st.sidebar.radio("Mode", ["Visualizer", "Head-to-Head (quick compare)"], index=0)

# ------------------------------
# Main Layout
# ------------------------------
top_left, top_right = st.columns([1.3, 0.7])

with top_left:
    st.subheader("⚡ Live Visualizer")
with top_right:
    st.subheader("📌 Complexity & Notes")
    complexity_cards(algo)
    if roast_mode:
        st.info(f"**Roast:** {ALGO_INFO[algo]['roast']}")

# ------------------------------
# Array Setup
# ------------------------------
random.seed(int(seed))
arr = [random.randint(5, 100) for _ in range(size)]

btn_col1, btn_col2, btn_col3 = st.columns([1, 1, 2])
with btn_col1:
    regen = st.button("🔄 New Array")
with btn_col2:
    run = st.button("▶️ Run", type="primary")
with btn_col3:
    st.caption("Tip: Smaller size + slower speed = prettier. Bigger size + faster speed = chaos.")

if regen:
    st.experimental_rerun()

placeholder_chart = st.empty()
placeholder_metrics = st.empty()
placeholder_commentary = st.empty()

# Initial plot
with placeholder_chart:
    plot_array(arr, title="Unsorted. Delusional. Vibrant.")

# ------------------------------
# Head-to-Head Mode (quick compare)
# ------------------------------
if mode == "Head-to-Head (quick compare)":
    st.markdown("## 🥊 Head-to-Head (Quick Compare)")
    a1, a2 = st.columns(2)
    with a1:
        algo_a = st.selectbox("Algorithm A", list(ALGO_INFO.keys()), index=0)
    with a2:
        algo_b = st.selectbox("Algorithm B", list(ALGO_INFO.keys()), index=2)

    test_arr = arr[:]

    def run_full(algo_name, base_arr):
        gen = get_generator(algo_name, base_arr)
        last = None
        start = time.perf_counter()
        for step in gen:
            last = step
        end = time.perf_counter()
        final_arr, _, comparisons, writes = last
        return (end - start), comparisons, writes, final_arr

    if st.button("Compare ⚔️"):
        tA, cA, wA, outA = run_full(algo_a, test_arr)
        tB, cB, wB, outB = run_full(algo_b, test_arr)

        r1, r2, r3 = st.columns(3)
        r1.metric("Winner (time)", algo_a if tA < tB else algo_b)
        r2.metric("Time A vs B", f"{tA:.4f}s vs {tB:.4f}s")
        r3.metric("Comparisons A vs B", f"{cA} vs {cB}")

        st.markdown("### 🔎 Breakdown")
        colA, colB = st.columns(2)
        with colA:
            st.markdown(f"**{algo_a}**")
            st.write(f"- Time: `{tA:.4f}s`")
            st.write(f"- Comparisons: `{cA}`")
            st.write(f"- Writes: `{wA}`")
        with colB:
            st.markdown(f"**{algo_b}**")
            st.write(f"- Time: `{tB:.4f}s`")
            st.write(f"- Comparisons: `{cB}`")
            st.write(f"- Writes: `{wB}`")

        if roast_mode:
            st.success("Conclusion: One algorithm was calm. The other was fighting for oxygen.")

    st.stop()

# ------------------------------
# Run Visualizer
# ------------------------------
if run:
    gen = get_generator(algo, arr)
    start_t = time.perf_counter()

    last_seen = None

    for step in gen:
        last_seen = step
        current_arr, highlight, comparisons, writes = step

        elapsed = time.perf_counter() - start_t

        with placeholder_chart:
            title = f"{algo} | Comparisons: {comparisons} | Writes: {writes}"
            plot_array(current_arr, highlight=highlight, title=title)

        with placeholder_metrics:
            m1, m2, m3 = st.columns(3)
            m1.metric("Comparisons", comparisons)
            m2.metric("Writes", writes)
            m3.metric("Elapsed", f"{elapsed:.2f}s")

        if roast_mode:
            if algo.startswith("Bubble") and comparisons > size * size * 0.2:
                placeholder_commentary.warning("Bubble Sort is still trying. Respectfully. 😭")
            elif algo.startswith("Insertion") and comparisons < size * size * 0.2:
                placeholder_commentary.info("Insertion Sort is quietly handling business.")
            elif algo.startswith("Merge"):
                placeholder_commentary.success("Merge Sort is delegating like a CEO.")

        time.sleep(float(speed))

    end_t = time.perf_counter()
    final_arr, _, comparisons, writes = last_seen

    st.markdown("## ✅ Sorted.")
    st.success(f"Done in {end_t - start_t:.2f}s. Algorithms don’t need motivation. They need structure. 🧠")
    if roast_mode:
        st.caption("You? Also deserve structure. Not vibes. 😌")
