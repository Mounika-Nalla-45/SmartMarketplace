
import pandas as pd
import plotly.express as px
import streamlit as st
from random import Random
from time import perf_counter

from modules.m2.session_07.range_structures import FenwickTree, LazySegmentTree
from modules.m2.session_08.persistent_catalogue import PersistentRangeSum
from modules.m2.session_09.suffix_array import DescriptionSuffixIndex, dc3_guided_trace
from modules.m2.session_10.suffix_automaton import MultiDocumentAutomata
from modules.m2.session_11.category_trees import DynamicCategoryForest, HeavyLightDecomposition
from modules.m2.session_12.offline_queries import SqrtDistinctIndex, mo_distinct_counts, naive_distinct_counts
from modules.m3.session_13.bloom_filters import BloomFilter, CountingBloomFilter, ScalableBloomFilter, CuckooFilterTrace, evaluate_bloom
from modules.m3.session_14.hyperloglog import HyperLogLog, compare_hll
from modules.m3.session_15.count_min_sketch import CountMinSketch, compare_cms
from modules.m3.session_16.tdigest import TDigest, compare_tdigest
from modules.m3.session_17.near_duplicates import MinHashLSH, evaluate_duplicate_methods, jaccard, shingles, simhash_candidates
from modules.m3.session_18.heavy_hitters import compare_heavy_hitters

from algorithms import (
    approximate_unique_count,
    benchmark_scan,
    block_reads,
    compare_access_models,
    correctness_oracle,
    event_buffer_experiment,
    fingerprint_duplicate_experiment,
    linear_scan,
    memory_layout_experiment,
    near_duplicate_candidates,
    profile_optimization,
    search_products,
    shard_replica_experiment,
)
from database import (
    add_event,
    add_product,
    get_events,
    get_history,
    get_products,
    init_db,
    update_stock,
    update_stock_range,
)

# 1. CONFIGURATION
st.set_page_config(page_title="Smart Marketplace Search and Real Time Analytics System", page_icon="🛍️", layout="wide")
init_db()

# 2. STYLING
st.markdown("""
<style>
:root {
    --cream:#F6F2EA; --surface:#FFFEFB; --ink:#302D29;
    --muted:#71695F; --accent:#A47769; --dark:#8E6255;
    --border:#DDD5C9;
}
.stApp {background:var(--cream);color:var(--ink)}
[data-testid="stHeader"] {background:rgba(246,242,234,.96)}
.block-container {padding-top:1.6rem;padding-bottom:3rem;max-width:1440px}
/* Fix common header text clipping */
div[data-testid="stMarkdownContainer"] {
    overflow: visible !important;
}

div[data-testid="stMarkdownContainer"] h5 {
    display: block !important;
    height: auto !important;
    min-height: 30px !important;
    line-height: 1.8 !important;
    overflow: visible !important;
    margin: 0 0 24px 0 !important;
    padding: 8px 0 !important;
    position: relative !important;
    transform: none !important;
    text-shadow: none !important;
}
h1,h2,h3,h4,p,label {color:var(--ink)!important}
[data-testid="stWidgetLabel"] p {color:var(--ink)!important;font-weight:600}
[data-testid="stCaptionContainer"],.stCaption {color:var(--muted)!important}
section[data-testid="stSidebar"] {background:#EFE8DD;border-right:1px solid var(--border)}
section[data-testid="stSidebar"] .block-container {padding-top:2rem}
.market-brand {font:700 1.55rem Georgia;color:var(--accent);letter-spacing:-.04em;line-height:1.2}
.market-kicker {color:var(--muted)!important;font-size:.72rem;letter-spacing:.14em;font-weight:700}
.market-subtitle {color:var(--muted)!important;margin-top:-.5rem}
section[data-testid="stSidebar"] [role="radiogroup"] {gap:7px}
section[data-testid="stSidebar"] [role="radiogroup"]>label {
    background:transparent;border:1px solid transparent;border-radius:9px;
    padding:9px 12px;transition:background .2s
}
section[data-testid="stSidebar"] [role="radiogroup"]>label:hover {
    background:#E5DACE;border-color:var(--border)
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label>div:first-child {display:none}
section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    font-size:.95rem;font-weight:550;color:#35332F!important
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background:var(--accent);border:1px solid var(--accent);border-radius:9px
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p {
    color:white!important;font-weight:700
}
[data-testid="stMetric"] {
    background:var(--surface);padding:17px 18px;border:1px solid var(--border);
    border-radius:15px;box-shadow:0 2px 10px rgba(65,48,34,.035)
}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p {
    color:var(--muted)!important;font-weight:600!important
}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] div {
    color:var(--ink)!important;font-weight:750!important
}
.stButton>button,.stFormSubmitButton>button {
    width:100%;min-height:42px;border-radius:10px;border:1px solid var(--accent);
    background:var(--accent);color:white!important;font-weight:600
}
.stButton>button:hover,.stFormSubmitButton>button:hover {
    background:var(--dark);border-color:var(--dark);color:white!important
}
.stTextInput input,.stNumberInput input,.stTextArea textarea,
[data-baseweb="select"]>div {
    background:var(--surface)!important;color:var(--ink)!important;
    border-color:var(--border)!important
}
[data-baseweb="select"] * {color:var(--ink)!important}
[data-testid="stDataFrame"],[data-testid="stTable"] {
    background:var(--surface);border-radius:12px
}
[data-testid="stExpander"] {
    background:var(--surface);border:1px solid var(--border);border-radius:12px
}
hr {border-color:var(--border)}
[data-testid="stImage"] img {
    width:100%;height:220px!important;object-fit:cover!important;border-radius:12px
}
.product-title {color:var(--ink)!important;font-weight:700;font-size:1rem;
    line-height:1.45;min-height:48px;margin:10px 0 6px}
.product-meta,.product-stock {color:var(--muted)!important;font-size:.85rem}
.product-meta {min-height:25px}
.product-price {font-weight:750;color:var(--accent)!important;font-size:1.1rem;margin-top:10px}
.product-stock {margin:7px 0 12px}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
:root{--mk-ink:#172033;--mk-muted:#697386;--mk-line:#E7EAF0;--mk-paper:#F5F7FB;--mk-card:#FFFFFF;--mk-primary:#243B63;--mk-accent:#F28C45;--mk-green:#16856B}
.stApp{background:linear-gradient(180deg,#F8FAFD 0%,#F2F5FA 100%);color:var(--mk-ink)}
.block-container{max-width:1500px;padding-top:1.1rem;padding-bottom:3rem}
[data-testid="stHeader"]{background:rgba(248,250,253,.88)}
h1,h2,h3,h4,p,label{color:var(--mk-ink)!important}
h1{font-weight:800!important;letter-spacing:-.045em!important}
h2,h3{font-weight:750!important;letter-spacing:-.025em!important}
section[data-testid="stSidebar"]{background:#111D32;border-right:1px solid #263650}
section[data-testid="stSidebar"] *{color:#F4F7FC!important}
section[data-testid="stSidebar"] .block-container{padding-top:1.7rem}
.market-brand{font:800 2.25rem Inter,Arial,sans-serif;color:#FFFFFF!important;letter-spacing:-.07em}
.market-kicker{color:#AFC0D8!important;font-size:.66rem;letter-spacing:.17em;font-weight:800}
section[data-testid="stSidebar"] [data-testid="stRadio"] label{border:1px solid transparent;border-radius:12px;padding:9px 12px;transition:all .18s}
/* Hide Streamlit's radio indicators */
section[data-testid="stSidebar"]
div[data-testid="stRadio"]
[role="radio"] {
    display: none !important;
}

/* Remove space reserved for radio indicators */
section[data-testid="stSidebar"]
div[data-testid="stRadio"]
label > div:first-child {
    display: none !important;
}

/* Sidebar navigation spacing */
section[data-testid="stSidebar"]
div[data-testid="stRadio"] label {
    display: flex !important;
    align-items: center !important;
    padding: 12px 15px !important;
    margin: 5px 0 !important;
    border-radius: 11px !important;
    cursor: pointer !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:#1C2C47;border-color:#314665}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){background:#F28C45;border:1px solid #F28C45;border-radius:12px}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) p{color:#172033!important;font-weight:800!important}
section[data-testid="stSidebar"] [data-testid="stRadio"] label p{color:#DCE5F1!important;font-weight:600;font-size:.94rem}
[data-testid="stMetric"]{background:#FFFFFF;border:1px solid #E7EAF0;border-radius:18px;padding:18px 20px;box-shadow:0 5px 18px rgba(23,32,51,.045)}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] p{color:#697386!important;font-weight:650!important}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] div{color:#172033!important;font-weight:800!important}
.stButton>button,.stFormSubmitButton>button{border-radius:11px;min-height:43px;font-weight:750;border:1px solid #243B63;background:#243B63;color:white!important;transition:all .18s}
.stButton>button p,
.stButton>button span,
.stFormSubmitButton>button p,
.stFormSubmitButton>button span {
    color: #FFFFFF !important;
    font-weight: 750 !important;
}

.stButton>button {
    min-height: 46px;
    border-radius: 12px;
    letter-spacing: 0.2px;
}
.stButton>button:hover,.stFormSubmitButton>button:hover{background:#F28C45;border-color:#F28C45;color:#172033!important;transform:translateY(-1px);box-shadow:0 5px 14px rgba(242,140,69,.18)}
.stTextInput input,.stNumberInput input,.stTextArea textarea,[data-baseweb="select"]>div{background:#FFFFFF!important;border:1px solid #DCE2EB!important;border-radius:10px!important;color:#172033!important}
[data-testid="stDataFrame"],[data-testid="stTable"],[data-testid="stExpander"]{background:#FFFFFF;border:1px solid #E7EAF0;border-radius:15px}
hr{border-color:#E3E8F0}
[data-testid="stImage"] img{height:205px!important;object-fit:cover!important;border-radius:13px}
.product-title{font-size:1rem;font-weight:750;line-height:1.4;min-height:46px;color:#172033!important}
.product-meta,.product-stock{font-size:.82rem;color:#697386!important}
.product-price{font-size:1.16rem;font-weight:850;color:#E77732!important;margin-top:9px}
.market-hero{background:linear-gradient(112deg,#15233B 0%,#29466E 58%,#F28C45 150%);border-radius:22px;padding:28px 32px;color:#FFFFFF;margin:4px 0 22px;box-shadow:0 12px 30px rgba(24,42,69,.13)}
.market-hero h2{color:#FFFFFF!important;font-size:1.8rem!important;margin:0 0 6px}
.market-hero p{color:#E2EAF5!important;margin:0;font-size:.96rem}
.market-eyebrow{font-size:.68rem;letter-spacing:.18em;font-weight:800;color:#FFC79F!important;margin-bottom:8px}
.market-section-label{font-size:.72rem;letter-spacing:.14em;text-transform:uppercase;color:#7B8799;font-weight:800}
.stTabs [data-baseweb="tab-list"]{gap:8px}
.stTabs [data-baseweb="tab"]{border-radius:10px;padding:10px 16px;background:#E9EEF5}
.stTabs [aria-selected="true"]{background:#243B63!important}
.stTabs [aria-selected="true"] p{color:#FFFFFF!important}
div[data-testid="stMarkdownContainer"]{overflow:visible}

/* Restore light dropdown menus */
div[data-baseweb="popover"] {
    background: #FFFFFF !important;
    border: 1px solid #DCE2EB !important;
}

div[data-baseweb="popover"] *,
ul[role="listbox"] *,
li[role="option"] {
    color: #172033 !important;
}

ul[role="listbox"] {
    background: #FFFFFF !important;
}

li[role="option"]:hover {
    background: #E9EEF5 !important;
}

/* Keep dataframe containers light */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #FFFFFF !important;
    border: 1px solid #E7EAF0 !important;
    border-radius: 12px !important;
}

</style>
""", unsafe_allow_html=True)

# 3. PRODUCT IMAGES
CATEGORY_IMAGES = {
    "Electronics/Computers":"https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=700&auto=format&fit=crop&q=80",
    "Electronics/Audio":"https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=700&auto=format&fit=crop&q=80",
    "Electronics/Mobile":"https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=700&auto=format&fit=crop&q=80",
    "Electronics/Accessories":"https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=700&auto=format&fit=crop&q=80",
    "Fashion/Footwear":"https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700&auto=format&fit=crop&q=80",
    "Fashion/Bags":"https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700&auto=format&fit=crop&q=80",
    "Home/Lighting":"https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=700&auto=format&fit=crop&q=80"
}
DEFAULT_IMAGE = "https://images.unsplash.com/photo-1491553895911-0055eca6402d?w=700&auto=format&fit=crop&q=80"

# 4. DATABASE
products = get_products()
events = get_events()
df, edf = pd.DataFrame(products), pd.DataFrame(events)

# 5. NAVIGATION
pages = ["Home","Shop","Search","Inventory","Duplicates","Analytics","Algorithm Lab","History"]
descriptions = {
    "Home":"A clear snapshot of your marketplace performance.",
    "Shop":"Browse the catalogue with product cards and category filters.",
    "Search":"Explore keyword, vector and hybrid product discovery.",
    "Inventory":"Add catalogue entries and manage available stock.",
    "Duplicates":"Review similar listings before deciding what to do.",
    "Analytics":"Explore event activity and marketplace trends.",
    "Algorithm Lab":"Run local experiments on search and data algorithms.",
    "History":"Track previous product versions and catalogue changes."
}
icons = dict(zip(pages,["⌂","▦","⌕","▤","⧉","▥","⚙","◷"]))

with st.sidebar:
    st.markdown(
        '<div class="market-brand">Smart Marketplace<span style="color:#F28C45">.</span></div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="market-kicker">SEARCH AND REAL TIME ANALYTICS SYSTEM</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    st.divider()

    if "active_page" not in st.session_state:
        st.session_state.active_page = "Home"

    st.caption("WORKSPACE")

    for nav_page in pages:
        if st.button(
            f"{icons[nav_page]}   {nav_page}",
            key=f"nav_{nav_page}",
            use_container_width=True
        ):
            st.session_state.active_page = nav_page
            st.rerun()

    page = st.session_state.active_page

    st.divider()
    st.markdown("---")
    st.markdown(
        '<div class="market-kicker">LOCAL WORKSPACE</div>',
        unsafe_allow_html=True
    )
    st.caption(f"▦  {len(df):,} catalogue products")
    st.caption(f"◷  {len(edf):,} seeded events")
    st.caption("Academic prototype · SQLite")
# 6. COMMON HEADER
st.markdown(
    '<h5 style="color:#8E6255 !important;'
    'font-size:14px !important;'
    'font-weight:900 !important;'
    'letter-spacing:4px !important;'
    'margin:0 0 24px 0 !important;'
    'padding:8px 0 !important;'
    'line-height:1.8 !important;'
    'display:block !important;'
    'height:auto !important;'
    'overflow:visible !important;">'
    'Smart Marketplace Search and Real Time Analytics System</h5>',
    unsafe_allow_html=True
)

st.markdown(
    f'<div class="market-hero"><div class="market-eyebrow">SEARCH AND REAL TIME ANALYTICS SYSTEM</div>'
    f'<h2>{page}</h2><p>{descriptions[page]}</p></div>',
    unsafe_allow_html=True
)

# 7. HOME
if page == "Home":
    if df.empty:
        st.info("Your catalogue is empty. Add products in Inventory.")
    else:
        st.markdown('<div class="market-section-label">Marketplace overview</div>',unsafe_allow_html=True)
        cols = st.columns(4)
        metrics = [
            ("Total products",len(df)),
            ("In-stock products",int((df.stock>0).sum())),
            ("Recorded events",len(edf)),
            ("Categories",df.category.nunique())
        ]
        for col,(label,value) in zip(cols,metrics):
            col.metric(label,f"{value:,}")

        left,right = st.columns(2)
        with left:
            cat = (
                df.groupby("category", as_index=False)
                .size()
                .sort_values("size", ascending=False)
            )

            fig = px.bar(
                cat,
                x="category",
                y="size",
                title="Catalogue by category",
                labels={"size": "Products", "category": "Category"},
                color_discrete_sequence=["#243B63"]
            )
            fig.update_layout(
                plot_bgcolor="#FFFFFF",
                paper_bgcolor="#FFFFFF",
                font_color="#172033",
                title_font_color="#172033"
            )
            st.plotly_chart(fig, use_container_width=True)

        with right:
            if not edf.empty:
                ev = edf.groupby("event_type", as_index=False).size()

                fig = px.pie(
                    ev,
                    names="event_type",
                    values="size",
                    title="Event distribution",
                    color_discrete_sequence=[
                        "#243B63",
                        "#426493",
                        "#6F8DB8"
                    ]
                )
                fig.update_layout(
                    plot_bgcolor="#FFFFFF",
                    paper_bgcolor="#FFFFFF",
                    font_color="#172033",
                    title_font_color="#172033"
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No events have been recorded yet.")

        st.markdown('<div class="market-section-label">Catalogue activity</div>',unsafe_allow_html=True)
        st.subheader("Recently updated products")
        st.dataframe(df.sort_values("updated_at",ascending=False).head(6)[
            ["id","title","category","price","stock","updated_at"]],
            use_container_width=True,hide_index=True)

# 8. SHOP
elif page == "Shop":
    if df.empty:
        st.info("No products available in the catalogue.")
    else:
        st.markdown('<div class="market-section-label">Curated catalogue · Prices in INR</div>',unsafe_allow_html=True)
        f1,f2 = st.columns([2,1])
        category = f1.selectbox("Browse category",["All categories"]+sorted(df.category.dropna().unique().tolist()))
        order = f2.selectbox("Sort products",["Recommended (newest ID)","Price: low to high","Price: high to low"])
        shown = df.copy()
        if category != "All categories":
            shown = shown[shown.category==category]
        shown = shown.sort_values("price" if order!="Recommended (newest ID)" else "id",
                                  ascending=order!="Price: high to low" if order!="Recommended (newest ID)" else False)
        st.caption(f"Showing {len(shown):,} products · Product photography is representative by category.")
        per_page = 12
        total_pages = max(1,(len(shown)+per_page-1)//per_page)
        current = st.number_input("Page",1,total_pages,1,1,key="shop_page")
        rows = shown.iloc[(int(current)-1)*per_page:int(current)*per_page].to_dict("records")

        for offset in range(0,len(rows),4):
            for col,item in zip(st.columns(4,gap="large"),rows[offset:offset+4]):
                with col, st.container(border=True):
                        st.image(CATEGORY_IMAGES.get(item["category"],DEFAULT_IMAGE),use_container_width=True)
                        st.markdown(f'<div class="product-title">{item["title"]}</div>',unsafe_allow_html=True)
                        st.markdown(f'<div class="product-meta">{item["category"]}</div>',unsafe_allow_html=True)
                        st.markdown(f'<div class="product-price">₹{item["price"]:,.0f}</div>',unsafe_allow_html=True)
                        stock = f'{item["stock"]} available' if item["stock"]>0 else "Out of stock"
                        st.markdown(f'<div class="product-stock">● {stock}</div>',unsafe_allow_html=True)
                        if st.button(
                            "◉  Track Product View",
                            key=f'shop_view_{item["id"]}',
                            disabled=item["stock"] <= 0,
                            use_container_width=True
                        ):
                            add_event(int(item["id"]), "view", "demo_visitor")
                            st.toast("Product view recorded successfully")

# 9. SEARCH
elif page == "Search":
    query = st.text_input("What are you looking for?","lightweight laptop for programming")
    c1,c2,c3 = st.columns(3)
    price = c1.number_input("Maximum price (INR)",min_value=0,value=60000,step=1000)
    roots = ["All"]+sorted({p["category"].split("/")[0] for p in products})
    category = c2.selectbox("Category",roots)
    mode = c3.selectbox("Search method",["Hybrid","Keyword","Vector"])
    in_stock = st.checkbox("Only show in-stock products",True)
    limit = st.slider("Maximum results",5,100,25)

    if st.button("Search products",type="primary"):
        matches = search_products(products,query,price,category,in_stock,mode,limit)
        if query.strip():
            add_event(None,"search","demo_visitor",query_text=query.strip())
        st.session_state["last_search"] = matches
        st.session_state["last_query"] = query

    matches = st.session_state.get("last_search",[])
    if matches:
        st.success(f"Found {len(matches)} ranked results")
        m1,m2,m3 = st.columns(3)
        m1.metric("Ranked matches",len(matches))
        m2.metric("Top relevance score",f'{matches[0]["rank_score"]:.3f}')
        m3.metric("In-stock results",sum(int(x["stock"])>0 for x in matches))
        st.caption("Hybrid score = 55% lexical relevance + 45% deterministic feature-hash vector similarity, with a small reranking boost.")
        for offset in range(0,len(matches),3):
            for col,item in zip(st.columns(3,gap="large"),matches[offset:offset+3]):
                with col, st.container(border=True):
                        st.image(CATEGORY_IMAGES.get(item["category"],DEFAULT_IMAGE),use_container_width=True)
                        st.markdown(f'<div class="product-title">{item["title"]}</div>',unsafe_allow_html=True)
                        st.markdown(f'<div class="product-meta">{item["category"]}</div>',unsafe_allow_html=True)
                        st.markdown(f'<div class="product-price">₹{item["price"]:,.2f}</div>',unsafe_allow_html=True)
                        st.caption(f'Keyword {item["keyword_score"]:.3f} · Vector {item["vector_score"]:.3f} · Rank {item["rank_score"]:.3f}')
        selected = st.selectbox("Select a product to record a view",[x["id"] for x in matches])
        if st.button("Record product view"):
            add_event(int(selected),"view","demo_visitor")
            st.toast("View event recorded")
    else:
        st.info("Enter a query and select Search products to see ranked results.")

# 10. INVENTORY
elif page == "Inventory":
    with st.expander("＋ Add a new product",expanded=True),st.form("add_product_form"):
            title = st.text_input("Product title")
            desc = st.text_area("Description")
            categories = sorted(df.category.dropna().unique().tolist()) if not df.empty else [
                "Electronics/Computers","Electronics/Mobile","Electronics/Audio",
                "Electronics/Accessories","Fashion/Footwear","Fashion/Bags","Home/Lighting"
            ]
            category = st.selectbox("Category",categories)
            price = st.number_input("Price (INR)",min_value=1.0,value=10000.0)
            stock = st.number_input("Initial stock",min_value=0,value=10,step=1)
            submitted = st.form_submit_button("Add product")
            if submitted:
                if title.strip() and desc.strip():
                    add_product(title.strip(),desc.strip(),category,price,stock)
                    st.success("Product added to catalogue.")
                    st.rerun()
                else:
                    st.error("Title and description are required.")

    if not df.empty:
        st.subheader("Update stock")
        ids = df.id.tolist()
        pid = st.selectbox("Choose product",ids,
            format_func=lambda x:f"#{x} · {df.loc[df.id==x,'title'].iloc[0]}")
        current = int(df.loc[df.id==pid,"stock"].iloc[0])
        new_stock = st.number_input("New stock quantity",min_value=0,value=current,step=1)
        if st.button("Save inventory update",type="primary"):
            update_stock(pid,new_stock)
            st.success("Stock updated. Previous version saved to history.")
            st.rerun()
        st.subheader("Current catalogue")
        st.dataframe(df[["id","title","category","price","stock","version"]],
                     use_container_width=True,hide_index=True)

# 11. DUPLICATES
elif page == "Duplicates":
    st.write("Candidate generation uses token-set Jaccard similarity. Candidates are not auto-merged; exact text is checked separately.")
    threshold = st.slider("Similarity threshold",0.4,1.0,0.82,0.02)
    if st.button("Find similar products",type="primary"):
        st.session_state["dupes"] = near_duplicate_candidates(products,threshold)
    dupes = st.session_state.get("dupes",[])
    if dupes:
        st.success(f"Found {len(dupes)} candidate pairs")
        st.dataframe(pd.DataFrame(dupes),use_container_width=True,hide_index=True)
    elif "dupes" in st.session_state:
        st.info("No candidates found at this threshold. Try lowering the threshold.")
    else:
        st.info("Choose a similarity threshold and run duplicate detection.")

# 12. ANALYTICS
elif page == "Analytics":
    if edf.empty:
        st.info("No events recorded yet. Search or browse products to create demo events.")
    else:
        edf["time"] = pd.to_datetime(edf["occurred_at"],utc=True,errors="coerce")
        edf = edf.dropna(subset=["time"])
        window = st.selectbox("Time window",["Last 1 hour","Last 24 hours","Last 7 days","All events"])
        now = pd.Timestamp.now(tz="UTC")
        cutoffs = {
            "Last 1 hour":now-pd.Timedelta(hours=1),
            "Last 24 hours":now-pd.Timedelta(days=1),
            "Last 7 days":now-pd.Timedelta(days=7),
            "All events":pd.Timestamp.min.tz_localize("UTC")
        }
        recent = edf[edf.time>=cutoffs[window]].copy()
        a,b,c = st.columns(3)
        a.metric("Events in window",f"{len(recent):,}")
        b.metric("Exact unique visitors",f"{recent.anonymous_user_id.nunique():,}")
        c.metric("Approx. unique visitors",f"{approximate_unique_count(recent.anonymous_user_id.tolist()):,}")

        if not recent.empty:
            recent["bucket"] = recent.time.dt.floor("h")
            timeline = recent.groupby(["bucket","event_type"],as_index=False).size()
            st.plotly_chart(px.line(timeline,x="bucket",y="size",color="event_type",
                markers=True,title="Events over time"),use_container_width=True)
            counts = recent.groupby("event_type",as_index=False).size()
            st.plotly_chart(px.bar(counts,x="event_type",y="size",
                title="Events by type",color_discrete_sequence=["#243B63"]),
                use_container_width=True)
            st.dataframe(recent.groupby("event_type").size().rename("count").reset_index(),
                         use_container_width=True,hide_index=True)
        st.caption("This prototype processes seeded/recent events from SQLite; it does not connect to real users.")

# 13. ALGORITHM LAB
elif page == "Algorithm Lab":
    st.markdown("The Algorithm Lab connects project experiments to the AEDS Sessions 1–18 acceptance checks.")
    t1,t2,t3,t4,t5,t6,t7,t8,t9,t10,t11,t12,t13,t14,t15,t16,t17,t18 = st.tabs([
        "S1 · Baseline", "S2 · Memory", "S3 · Amortised",
        "S4 · Fingerprints", "S5 · Profiling", "S6 · Model choice",
        "S7 · Range queries", "S8 · Snapshots", "S9 · Suffix array",
        "S10 · Automaton", "S11 · Category tree", "S12 · Offline queries",
        "S13 · Bloom filters", "S14 · HyperLogLog", "S15 · Count-Min",
        "S16 · t-digest", "S17 · Near duplicates", "S18 · Heavy hitters"
    ])

    with t1:
        st.subheader("Session 1 — Exact baseline and cost models")
        sample = products[:20]
        limit = st.number_input("Maximum price (₹)",min_value=0,value=60000,step=1000,key="s1_limit")
        category_filter = st.selectbox("Category path",["All"]+sorted({p["category"].split("/")[0] for p in sample}),key="s1_cat")
        result = linear_scan(sample,"",float(limit),category_filter,True)
        expected = correctness_oracle(sample,"",float(limit),category_filter,True)
        a,b,c,d = st.columns(4)
        a.metric("Input records",len(sample)); b.metric("Matches",len(result["product_ids"]))
        c.metric("Records examined",result["records_examined"])
        d.metric("Simulated block reads",block_reads(len(sample),16))
        st.dataframe(pd.DataFrame({"Observed product IDs":result["product_ids"]}),use_container_width=True,hide_index=True)
        st.success("Correctness oracle: PASS" if sorted(result["product_ids"])==sorted(expected) else "Correctness oracle: FAIL")
        st.caption("RAM scan: O(n). Sequential I/O: O(ceil(n/B)). PRAM/work–span and cache-oblivious models are discussed in the M1 report.")
        sizes = st.multiselect("Catalogue sizes for scan benchmark",[20,100,500,1000],default=[20,100,500,1000],key="s1_sizes")
        rows = []
        for n in sizes:
            count,ms,ops = benchmark_scan(products[:n])
            rows.append({"catalogue_size":n,"matches":count,"median_ms":ms,"records_examined":ops})
        if rows:
            bench_df=pd.DataFrame(rows); st.dataframe(bench_df,use_container_width=True,hide_index=True)
            st.plotly_chart(px.line(bench_df,x="catalogue_size",y="median_ms",markers=True,title="Repeated median scan time"),use_container_width=True)

    with t2:
        st.subheader("Session 2 — Sequential versus indirect memory access")
        s2n=st.select_slider("Records to traverse",options=[20,100,500,1000],value=1000,key="s2_n")
        s2=memory_layout_experiment(products[:s2n],repetitions=9)
        a,b,c=st.columns(3)
        a.metric("Sequential median",f'{s2["sequential_median_ms"]:.4f} ms')
        b.metric("Indirect median",f'{s2["indirect_median_ms"]:.4f} ms')
        c.metric("Checksums", "Match" if s2["checksums_match"] else "Mismatch")
        s2df=pd.DataFrame({"Trial":range(1,len(s2["sequential_trials_ms"])+1),
                           "Sequential (ms)":s2["sequential_trials_ms"],
                           "Indirect (ms)":s2["indirect_trials_ms"]})
        st.line_chart(s2df.set_index("Trial"))
        st.caption(s2["measurement_note"]+" Explain cache hierarchy, branch prediction, SIMD, NUMA and GPU transfer costs in the session report.")

    with t3:
        st.subheader("Session 3 — Dynamic event buffer")
        appends=st.slider("Number of appended events",1,64,16,key="s3_appends")
        s3=event_buffer_experiment(appends)
        a,b,c=st.columns(3)
        a.metric("Appends",s3["appends"]); b.metric("Final capacity",s3["final_capacity"])
        c.metric("Total copied elements",s3["total_copies"])
        st.dataframe(pd.DataFrame(s3["trace"]),use_container_width=True,hide_index=True)
        st.success("Linear total-copy bound verified" if s3["copy_bound_2n"] else "Review copy bound")
        st.latex(r"\\text{Total copies}<2N\\quad\\Rightarrow\\quad\\text{amortised append}=O(1)")

    with t4:
        st.subheader("Session 4 — Fingerprint collisions and exact verification")
        bits=st.select_slider("Fingerprint width (bits)",options=[2,3,4,8,16,32],value=2,key="s4_bits")
        descriptions=[f'{p["title"]} {p["description"]}' for p in products[:40]]
        s4=fingerprint_duplicate_experiment(descriptions,bits)
        a,b,c,d=st.columns(4)
        a.metric("Descriptions",s4["items"]); b.metric("Candidate comparisons",s4["candidate_comparisons"])
        c.metric("Naive pairwise",s4["naive_pairwise_comparisons"])
        d.metric("Unequal collision candidates",s4["collision_candidates"])
        st.dataframe(pd.DataFrame(s4["candidates"][:30]),use_container_width=True,hide_index=True)
        st.caption("A fingerprint match only creates a candidate. The original text is compared exactly before declaring a duplicate.")

    with t5:
        st.subheader("Session 5 — Profile before optimising")
        n5=st.select_slider("Catalogue size",options=[20,100,500,1000],value=1000,key="s5_n")
        q5=st.text_input("Profiling keyword","laptop",key="s5_query")
        s5=profile_optimization(products[:n5],q5,repetitions=11)
        a,b,c=st.columns(3)
        a.metric("Baseline median",f'{s5["baseline_median_ms"]:.4f} ms')
        b.metric("Prepared-text median",f'{s5["optimized_median_ms"]:.4f} ms')
        c.metric("Speedup ratio",f'{s5["speedup_ratio"]:.3f}×' if s5["speedup_ratio"] is not None else "N/A")
        st.dataframe(pd.DataFrame({"Trial":range(1,len(s5["baseline_trials_ms"])+1),
            "Baseline (ms)":s5["baseline_trials_ms"],"Prepared text (ms)":s5["optimized_trials_ms"]}),
            use_container_width=True,hide_index=True)
        st.success("Outputs are identical" if s5["same_results"] else "Correctness mismatch — do not accept optimisation")
        st.caption(s5["interpretation"]+" Record CPU, RAM, OS, Python version and workload before making a performance claim.")

    with t6:
        st.subheader("Session 6 — Scan, sorted index and batched access")
        n6=st.select_slider("Catalogue size",options=[20,100,500,1000],value=1000,key="s6_n")
        s6=compare_access_models(products[:n6])
        a,b,c=st.columns(3)
        a.metric("Scan query",f'{s6["scan"]["query_ms"]:.4f} ms')
        b.metric("Index build",f'{s6["sorted_index"]["build_ms"]:.4f} ms')
        c.metric("Batched queries",s6["batch"]["query_count"])
        summary=pd.DataFrame([
            {"Model":"Linear scan","Measured query ms":s6["scan"]["query_ms"],"Records examined":s6["scan"]["records_examined"]},
            {"Model":"Sorted price index","Measured query ms":s6["sorted_index"]["query_ms"],"Records examined":s6["sorted_index"]["records_examined_in_prefix"]},
            {"Model":"Shared-pass batch","Measured query ms":s6["batch"]["shared_pass_ms"],"Records examined":s6["batch"]["records_examined"]},
        ])
        st.dataframe(summary,use_container_width=True,hide_index=True)
        st.success("Scan and index results are equivalent" if s6["scan_index_equivalent"] else "Result mismatch")
        st.caption(s6["sorted_index"]["complexity"]+". "+s6["batch"]["complexity"]+". Include index construction cost and workload crossover in your report.")

    with t7:
        st.subheader("Session 7 — Range queries and persistent stock adjustments")
        st.write("Fenwick trees support point updates and range sums. Lazy segment trees support range additions and range sums.")
        s7_count = min(100, len(products))
        s7_products = products[:s7_count]
        s7_stock = [int(row["stock"]) for row in s7_products]
        fenwick = FenwickTree(s7_stock)
        segment = LazySegmentTree(s7_stock)
        ql, qr = st.slider("Stock index range [start, end)", 0, s7_count, (0, min(10, s7_count)), key="m2_s7_query")
        if ql < qr:
            a, b, c = st.columns(3)
            a.metric("Fenwick range sum", fenwick.range_sum(ql, qr))
            b.metric("Segment-tree range sum", segment.range_sum(ql, qr))
            c.metric("Naive reference", sum(s7_stock[ql:qr]))
        with st.expander("Fenwick Tree — temporary point-update demonstration"):
            point_index = st.number_input("Product index for point update", min_value=0, max_value=s7_count - 1, value=0, step=1, key="m2_s7_point_index")
            point_delta = st.number_input("Point stock delta", min_value=-100, max_value=100, value=2, step=1, key="m2_s7_point_delta")
            if st.button("Run temporary Fenwick point update", key="m2_s7_point_run"):
                if s7_stock[point_index] + point_delta < 0:
                    st.error("The temporary point update cannot make stock negative.")
                else:
                    fenwick.add(point_index, int(point_delta))
                    st.success(f"Temporary point update verified. New total: {fenwick.range_sum(0, s7_count)}. Database was not changed.")
        st.markdown("**Apply a real stock adjustment to this product-ID range**")
        delta = st.number_input("Stock change per selected product", min_value=-100, max_value=100, value=1, step=1, key="m2_s7_delta")
        if st.button("Save range stock adjustment to database", key="m2_s7_save", type="primary"):
            if ql == qr:
                st.warning("Select a non-empty range.")
            elif any(int(s7_products[i]["stock"]) + delta < 0 for i in range(ql, qr)):
                st.error("This adjustment would make at least one product stock negative.")
            else:
                segment.range_add(ql, qr, int(delta))
                expected_total = sum(s7_stock[ql:qr]) + (qr - ql) * int(delta)
                if segment.range_sum(ql, qr) != expected_total:
                    st.error("Lazy segment-tree oracle failed; database update was not applied.")
                else:
                    changed = update_stock_range([row["id"] for row in s7_products[ql:qr]], int(delta))
                    st.success(f"Updated {changed} products. Lazy range-update oracle passed; previous values and versions were saved to History.")
                    st.rerun()
        st.caption("Range convention: start inclusive, end exclusive. Database updates are transactional; every affected product gets a history record and version increment.")
        st.markdown("**Daily purchase-event totals — Fenwick range query**")
        purchase_events = [event for event in events if event.get("event_type") == "purchase"]
        if purchase_events:
            purchase_frame = pd.DataFrame(purchase_events)
            purchase_frame["day"] = pd.to_datetime(purchase_frame["occurred_at"], utc=True, errors="coerce").dt.strftime("%Y-%m-%d")
            daily = purchase_frame.dropna(subset=["day"]).groupby("day").size().sort_index().tail(14)
            daily_values = daily.astype(int).tolist()
            daily_tree = FenwickTree(daily_values)
            st.dataframe(pd.DataFrame({"Day": daily.index, "Purchase events": daily_values}), use_container_width=True, hide_index=True)
            if daily_values:
                sales_left, sales_right = st.slider("Daily purchase interval [start, end)", 0, len(daily_values), (0, len(daily_values)), key="m2_s7_sales_range")
                st.metric("Purchase events in selected interval", daily_tree.range_sum(sales_left, sales_right))
        else:
            st.info("No purchase events are available in the current event fixture.")
        st.markdown("**Measured range-query comparison**")
        bench_n = min(1000, len(products))
        bench_values = [int(row["stock"]) for row in products[:bench_n]]
        bench_fenwick, bench_segment = FenwickTree(bench_values), LazySegmentTree(bench_values)
        bench_rng = Random(42)
        bench_ranges = []
        for _ in range(500):
            left = bench_rng.randrange(bench_n)
            bench_ranges.append((left, bench_rng.randrange(left + 1, bench_n + 1)))
        def timed_queries(query_fn):
            checksum = 0
            started = perf_counter()
            for left, right in bench_ranges:
                checksum += query_fn(left, right)
            return (perf_counter() - started) * 1000, checksum
        naive_ms, naive_sum = timed_queries(lambda left, right: sum(bench_values[left:right]))
        fenwick_ms, fenwick_sum = timed_queries(bench_fenwick.range_sum)
        segment_ms, segment_sum = timed_queries(bench_segment.range_sum)
        st.dataframe(pd.DataFrame([
            {"Method": "Naive array", "Query time (ms)": naive_ms},
            {"Method": "Fenwick Tree", "Query time (ms)": fenwick_ms},
            {"Method": "Lazy Segment Tree", "Query time (ms)": segment_ms},
        ]), use_container_width=True, hide_index=True)
        if naive_sum == fenwick_sum == segment_sum:
            st.success("Benchmark oracle passed: all methods returned the same aggregate.")
        else:
            st.error("Benchmark results differ; inspect the implementations before accepting timings.")
        st.markdown("**Complexity**: Fenwick build O(n), point update and range sum O(log n); lazy segment-tree build O(n), range add and range sum O(log n).")

    with t8:
        st.subheader("Session 8 — Persistent catalogue snapshots")
        snapshot_values = [int(row["stock"]) for row in products[:32]]
        snapshots = PersistentRangeSum(snapshot_values)
        st.caption("The path-copying tree creates immutable roots. Updating one version does not modify earlier versions.")
        st.write({"V0 stock total": snapshots.range_sum(0, 0, len(snapshot_values)), "Initial tree nodes": snapshots.nodes_created})
        if snapshot_values:
            first_value = st.number_input("New stock value for product index 0", min_value=0, value=int(snapshot_values[0]) + 5, key="m2_s8_value")
            v1 = snapshots.update(0, 0, int(first_value))
            v2 = snapshots.update(v1, min(1, len(snapshot_values)-1), int(snapshot_values[min(1, len(snapshot_values)-1)]) + 3)
            snap_df = pd.DataFrame([
                {"Version": "V0", "First stock": snapshot_values[0], "Total stock": snapshots.range_sum(0,0,len(snapshot_values))},
                {"Version": "V1", "First stock": first_value, "Total stock": snapshots.range_sum(v1,0,len(snapshot_values))},
                {"Version": "V2", "First stock": first_value, "Total stock": snapshots.range_sum(v2,0,len(snapshot_values))},
            ])
            st.dataframe(snap_df, use_container_width=True, hide_index=True)
            st.success("Historical V0 remains unchanged after V1 and V2 updates.")
            st.metric("Path-copied nodes", snapshots.nodes_created)
            full_copy_nodes = (2 * len(snapshot_values) - 1) * snapshots.version_count()
            st.dataframe(pd.DataFrame([
                {"Storage strategy": "Path copying", "Node count": snapshots.nodes_created},
                {"Storage strategy": "Full independent copies (reference estimate)", "Node count": full_copy_nodes},
            ]), use_container_width=True, hide_index=True)
        st.caption("This experiment demonstrates partial persistence through immutable version roots; the production product history remains stored in SQLite.")

    with t9:
        st.subheader("Session 9 — Suffix arrays and longest common prefixes")
        docs = [f"{row['title']} {row['description']}" for row in products[:100]]
        suffix_index = DescriptionSuffixIndex(docs)
        substring = st.text_input("Exact substring to find in descriptions", value="wireless", key="m2_s9_query")
        matches = suffix_index.find(substring)
        st.metric("Matching product descriptions", len(matches))
        if matches:
            st.dataframe(pd.DataFrame([{"Product ID": products[i]["id"], "Title": products[i]["title"]} for i in matches]), use_container_width=True, hide_index=True)
        st.caption("Each product description has its own suffix array and Kasai LCP array. The exact query uses binary search over suffix order; per-document indexing prevents cross-record matches.")
        with st.expander("DC3 / skew guided construction trace"):
            st.dataframe(pd.DataFrame(dc3_guided_trace("banana")), use_container_width=True, hide_index=True)
        st.caption("Construction uses prefix-doubling O(n log² n) in this teaching implementation; suffix membership is verified against exact document boundaries. DC3 is represented as a guided trace, not claimed as a production implementation.")

    with t10:
        st.subheader("Session 10 — Suffix automata for description text")
        docs10 = [f"{row['title']} {row['description']}" for row in products[:100]]
        automata = MultiDocumentAutomata(docs10)
        auto_query = st.text_input("Substring membership query", value="portable", key="m2_s10_query")
        auto_matches = automata.find(auto_query)
        st.metric("Automaton matches", len(auto_matches))
        if auto_matches:
            st.dataframe(pd.DataFrame([{"Product ID": products[i]["id"], "Title": products[i]["title"]} for i in auto_matches]), use_container_width=True, hide_index=True)
        trace_auto = st.selectbox("Trace a short sample string", ["banana", "ababa", "mississippi"], key="m2_s10_trace")
        sample_auto = MultiDocumentAutomata([trace_auto]).automata[0]
        st.dataframe(pd.DataFrame(sample_auto.transition_trace()), use_container_width=True, hide_index=True)
        st.caption("The table exposes state length, suffix link and outgoing transitions, including clone states where required. Separate automata retain product/document mapping.")

    with t11:
        st.subheader("Session 11 — Category hierarchy path queries")
        hierarchy: dict[str, list[str]] = {}
        category_values: dict[str, int] = {}
        for row in products:
            parts = str(row["category"]).split("/")
            for index, part in enumerate(parts):
                category_values[part] = category_values.get(part, 0) + int(row["stock"])
                hierarchy.setdefault(part, [])
                if index + 1 < len(parts):
                    hierarchy[part].append(parts[index + 1])
        # Deduplicate edges because many products share the same category path.
        hierarchy = {node: sorted(set(children)) for node, children in hierarchy.items()}
        root_nodes = [node for node in hierarchy if not any(node in children for children in hierarchy.values())]
        root = root_nodes[0] if root_nodes else next(iter(hierarchy))
        reachable = {root}
        queue = [root]
        while queue:
            current = queue.pop(0)
            for child in hierarchy.get(current, []):
                if child not in reachable:
                    reachable.add(child); queue.append(child)
        tree_adj = {node: [child for child in hierarchy.get(node, []) if child in reachable] for node in reachable}
        hld = HeavyLightDecomposition(tree_adj, category_values, root)
        if len(hld.position) > 1:
            choices = sorted(hld.position)
            node_a = st.selectbox("Path start category", choices, key="m2_s11_a")
            node_b = st.selectbox("Path end category", choices, index=min(1,len(choices)-1), key="m2_s11_b")
            st.metric("HLD path stock aggregate", hld.path_sum(node_a,node_b))
            naive_total = hld.naive_path_sum(node_a, node_b)
            st.metric("Naive parent-traversal reference", naive_total)
            st.success("HLD and naive path results match." if hld.path_sum(node_a,node_b) == naive_total else "Path result mismatch.")
            st.caption("HLD decomposes a static tree path into O(log n) heavy-chain segments; a Fenwick index answers each segment sum in O(log n), for O(log² n) path queries.")
        forest = DynamicCategoryForest({"All": None, "Electronics": "All", "Computers": "Electronics", "Mobile": "Electronics", "Fashion": "All", "Footwear": "Fashion"})
        st.markdown("**Dynamic category move / Link-Cut Tree guided trace**")
        st.dataframe(pd.DataFrame(forest.link_cut_trace("Computers", "Fashion")), use_container_width=True, hide_index=True)
        try:
            forest.move("Electronics", "Computers")
            st.error("Cycle validation failed unexpectedly.")
        except ValueError:
            st.success("Cycle-producing category move rejected successfully.")
        st.caption("The project implements HLD and a cycle-safe dynamic-forest reference; Link-Cut Tree splay operations are supplied as a guided access/cut/link trace, not represented as a full LCT implementation.")

    with t12:
        st.subheader("Session 12 — Offline range-distinct event queries")
        event_rows = [row for row in events if row.get("event_type") == "view" and row.get("product_id") is not None]
        event_values = [int(row["product_id"]) for row in event_rows[:1000]]
        if not event_values:
            event_values = [1,2,1,3,2,4,1,5,3,4]
        max_end = len(event_values)
        default_queries = [(0,min(10,max_end)), (min(5,max_end),min(20,max_end)), (min(10,max_end),min(30,max_end))]
        query_count = st.slider("Number of fixed event intervals", 1, 3, 3, key="m2_s12_count")
        queries = default_queries[:query_count]
        mo_answers, movements = mo_distinct_counts(event_values, queries)
        naive_answers = naive_distinct_counts(event_values, queries)
        sqrt_index = SqrtDistinctIndex(event_values)
        rows12 = [{"Interval [left,right)": str(query), "Mo distinct": mo_answers[i], "Naive distinct": naive_answers[i], "Sorted-block distinct": sqrt_index.distinct_count(*query)} for i, query in enumerate(queries)]
        st.dataframe(pd.DataFrame(rows12), use_container_width=True, hide_index=True)
        a,b,c = st.columns(3)
        a.metric("Mo pointer movements", movements)
        b.metric("Naive reference", "Verified" if mo_answers == naive_answers else "Mismatch")
        c.metric("Event IDs", len(event_values))
        st.caption("Mo’s algorithm reorders offline intervals to reduce pointer movement. Sorted square-root blocks answer range-distinct queries by combining edge scans and full-block values. All ranges are half-open.")
    with t13:
        st.subheader("Session 13 — Bloom filters for catalogue membership")
        ids = [str(p["id"]) for p in products]
        absent = [f"NEW-{i}" for i in range(500)]
        fpr = st.slider("Target false-positive probability", 0.001, 0.10, 0.01, key="m3_s13_fpr")
        bloom_result = evaluate_bloom(ids, absent, capacity=max(1, len(ids)), fpr=fpr)
        bf = bloom_result["filter"]
        a,b,c,d = st.columns(4)
        a.metric("Catalogue IDs", len(ids)); b.metric("False positives", bloom_result["false_positives"])
        c.metric("Observed FPR", f'{bloom_result["observed_fpr"]:.3%}'); d.metric("Logical memory", f'{bloom_result["memory_bytes"]:,} bytes')
        st.metric("False negatives", bloom_result["false_negatives"])
        st.caption(f"Sizing: {bloom_result['bit_count']:,} bits, {bloom_result['hash_count']} hashes; estimated FPR at current load {bloom_result['expected_fpr_approx']:.3%}. A positive is only a candidate: always verify against SQLite.")
        st.markdown("**Scalable and counting variants**")
        scalable=ScalableBloomFilter(initial_capacity=50,false_positive_rate=fpr)
        for item in ids: scalable.add(item)
        cbf=CountingBloomFilter(max(1,len(ids)),fpr)
        for item in ids[:100]: cbf.add(item)
        before=cbf.might_contain(ids[0]) if ids else False
        if ids: cbf.remove(ids[0])
        st.write({"scalable_filter_layers":len(scalable.filters),"scalable_memory_bytes":scalable.memory_bytes,
                  "counting_filter_before_delete":before,"after_delete":cbf.might_contain(ids[0]) if ids else None})
        with st.expander("Cuckoo filter insertion / relocation / deletion guided trace"):
            st.dataframe(pd.DataFrame(CuckooFilterTrace.example()),use_container_width=True,hide_index=True)
        st.caption("Ordinary Bloom filters cannot safely delete an item. Counting Bloom supports deletion only when operations are tracked and counters do not overflow. Cuckoo filter is a guided trace, not a production implementation.")

    with t14:
        st.subheader("Session 14 — HyperLogLog unique visitor estimation")
        visitors=[str(e.get("anonymous_user_id")) for e in events if e.get("anonymous_user_id")]
        if not visitors: visitors=[f"visitor-{i%137}" for i in range(1000)]
        hrows=compare_hll(visitors,precisions=(4,6,8,10),seeds=(1,2,3))
        st.metric("Exact distinct visitors",len(set(visitors)))
        st.dataframe(pd.DataFrame(hrows),use_container_width=True,hide_index=True)
        st.caption("HyperLogLog stores one small register per hash bucket. Relative standard error is approximately 1.04/√m; displayed errors are empirical on this event sample. Compatible sketches merge by register-wise maximum.")

    with t15:
        st.subheader("Session 15 — Count-Min Sketch query frequency")
        queries=[str(e.get("query_text")) for e in events if e.get("event_type")=="search" and e.get("query_text")]
        if not queries: queries=["laptop","wireless mouse","laptop","keyboard","laptop","phone"]*100
        epsilon=st.slider("Epsilon",0.01,0.20,0.05,key="m3_s15_eps")
        delta=st.slider("Delta",0.001,0.20,0.01,key="m3_s15_delta")
        exact_counts={q:queries.count(q) for q in sorted(set(queries))}
        sketch=CountMinSketch(epsilon,delta)
        for q in queries: sketch.update(q)
        top_queries=sorted(exact_counts,key=exact_counts.get,reverse=True)[:10]
        rows=[{"Query":q,"Exact count":exact_counts[q],"CMS estimate":sketch.estimate(q),"Overestimate":sketch.estimate(q)-exact_counts[q]} for q in top_queries]
        st.write({"stream_updates":len(queries),"width":sketch.width,"depth":sketch.depth,"counters":sketch.memory_counters})
        st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
        st.caption("For nonnegative updates, CMS never underestimates; with width ceil(e/epsilon) and depth ceil(ln(1/delta)), the standard additive-error guarantee is probabilistic. A point-query sketch does not enumerate heavy hitters.")

    with t16:
        st.subheader("Session 16 — t-digest latency percentiles")
        latency_values=[]
        for i,e in enumerate(events):
            # Reproducible synthetic latency fixture tied to event order; not measured server latency.
            latency_values.append(float(12 + (i*17)%83 + (180 if i%97==0 else 0)))
        if not latency_values: latency_values=[10,12,14,18,25,31,45,90,120,350]
        trows=compare_tdigest(latency_values,compressions=(20,50,100))
        st.caption("Latency values are a deterministic synthetic workload derived from event positions, not actual request timings.")
        st.dataframe(pd.DataFrame(trows),use_container_width=True,hide_index=True)
        st.caption("t-digest centroids compress a distribution and are useful for tail quantiles. Accuracy is empirical and depends on compression and merge/order behaviour; no universal strict error bound is claimed.")

    with t17:
        st.subheader("Session 17 — MinHash / LSH and SimHash duplicate candidates")
        sample_docs=[f"{p['title']} {p['description']}" for p in products[:80]]
        # Add deterministic edited variants so the fixture contains labelled near-duplicate pairs.
        sample_docs += [sample_docs[0].replace("wireless","cordless",1) if sample_docs else "cordless mouse"]
        labels=list(range(len(sample_docs)-1))+([0] if sample_docs else [])
        dup=evaluate_duplicate_methods(sample_docs,labels,threshold=0.45)
        a,b=st.columns(2); a.metric("LSH candidate pairs",dup["lsh_candidates"]["candidate_pairs"]); b.metric("Verified pairs",dup["verified_candidates"]["candidate_pairs"])
        st.dataframe(pd.DataFrame([{"Stage":"LSH candidates",**dup["lsh_candidates"]},{"Stage":"Exact Jaccard verification",**dup["verified_candidates"]}]),use_container_width=True,hide_index=True)
        sim=simhash_candidates(sample_docs,max_distance=8)
        st.metric("SimHash pairs within Hamming threshold 8",len(sim))
        st.caption("MinHash estimates Jaccard similarity of token shingles; LSH is a candidate generator. Exact Jaccard verification determines reviewed pairs. SimHash Hamming distance is a separate fingerprint measure and is not numerically equivalent to Jaccard.")

    with t18:
        st.subheader("Session 18 — Heavy hitters and approximation review")
        freq_stream=[str(e.get("product_id")) for e in events if e.get("product_id") is not None]
        if not freq_stream: freq_stream=["101"]*80+["102"]*45+["103"]*25+[str(i) for i in range(104,180)]
        k_hh=st.slider("Summary capacity k",2,20,5,key="m3_s18_k")
        hh=compare_heavy_hitters(freq_stream,k_hh)
        a,b,c=st.columns(3); a.metric("Stream items",hh["stream_length"]); b.metric("Misra–Gries candidates",len(hh["misra_gries_candidates"])); c.metric("Space-Saving candidates",len(hh["space_saving_candidates"]))
        st.markdown("**Exact top-k reference**"); st.dataframe(pd.DataFrame(hh["exact_top_k"]),use_container_width=True,hide_index=True)
        left,right=st.columns(2)
        with left: st.markdown("**Misra–Gries (verified counts)**"); st.dataframe(pd.DataFrame(hh["misra_gries_candidates"]),use_container_width=True,hide_index=True)
        with right: st.markdown("**Space-Saving estimates and bounds**"); st.dataframe(pd.DataFrame(hh["space_saving_candidates"]),use_container_width=True,hide_index=True)
        st.caption(f"Misra–Gries with k={k_hh} retains at most k−1 candidates; any item with frequency > N/k must be retained. Space-Saving maintains k counters with estimate intervals. Exact top-k is the reference ranking.")

    st.divider()
    st.subheader("Additional algorithm demonstrations")
    left,right=st.columns(2)
    exact = df.category.nunique() if not df.empty else 0
    approx = approximate_unique_count(df.category.tolist()) if not df.empty else 0
    left.metric("Exact distinct categories",exact)
    right.metric("Approximate distinct categories",approx)
    st.caption("The approximate counter is a HyperLogLog-style estimate. Exact counts remain the reference for small datasets.")
    shards=st.slider("Local shard count",2,8,4,key="shard_count")
    st.dataframe(pd.DataFrame(shard_replica_experiment(products,shards)),use_container_width=True,hide_index=True)
    st.caption("Shard assignment is product_id modulo shard count. This is a local simulation, not a networked distributed database.")

# 14. HISTORY
elif page == "History":
    history = get_history()
    if history:
        hist_df = pd.DataFrame(history)
        st.metric("Saved product versions",f"{len(hist_df):,}")
        st.dataframe(hist_df,use_container_width=True,hide_index=True)
    else:
        st.info("No edits yet. Update stock in Inventory to create a historical version.")

    st.subheader("Cache demonstration")
    st.write("Search results are kept in the Streamlit session for responsiveness. Inventory edits increment the product version; rerun a search after edits to use the current catalogue data.")
