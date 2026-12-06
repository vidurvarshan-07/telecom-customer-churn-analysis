from html import escape

import streamlit as st

from dashboard.filters import RANGES, defaults


def sidebar(full):
    baseline = defaults(full)

    def reset():
        st.session_state["filter_generation"] += 1

    generation = st.session_state.setdefault("filter_generation", 0)

    with st.sidebar:
        st.divider()
        st.markdown("#### Customer filters")
        st.button("Reset all filters", on_click=reset)
        selection = {
            "contract": st.multiselect("Contract type", baseline["contract"], baseline["contract"],
                                       key=f"filter_contract_{generation}"),
            "status": st.multiselect("Churn status", baseline["status"], baseline["status"],
                                     key=f"filter_status_{generation}"),
        }
        for field, label in RANGES.items():
            low, high = baseline[field]
            selection[field] = (st.slider(label, low, high, (low, high), key=f"filter_{field}_{generation}")
                                if low < high else (low, high))
        st.caption("Dataset provenance, observation window and currency are unverified.")
    return selection, baseline


def population(selected, full, selection, baseline):
    st.caption(f"Selected population · {len(selected):,} of {len(full):,} customers "
               f"({len(selected)/len(full):.1%})")
    changes = []
    for key, value in selection.items():
        if value != baseline[key]:
            description = ("–".join(map(str, value)) if isinstance(value, tuple)
                           else ", ".join(value) or "None")
            changes.append(f"{RANGES.get(key, key.title())} = {description}")
    st.caption(" · ".join(changes) if changes else "All filters at defaults")
    if selection["status"] != baseline["status"]:
        st.warning("Churn status changes the denominator and can force descriptive rates to 0% or 100%. "
                   "Risk rankings use both outcomes.")


def has_rows(data):
    if data.empty:
        st.info("No customers match this selection. Broaden or reset the filters to explore the data.")
        return False
    return True


def show(fig):
    with st.container(border=True):
        title = fig.layout.title.text
        if title:
            st.markdown(f"**{title}**")
            fig.update_layout(title_text=None, margin_t=42)
        st.plotly_chart(fig, width="stretch", theme=None,
                       config={"displaylogo": False, "responsive": True,
                               "toImageButtonOptions": {"format": "png", "scale": 2}})


def heading(title, subtitle, executive=False):
    css = "churn-hero" if executive else "page-heading"
    st.html(f'<header class="{css}"><h1>{escape(title)}</h1><p>{escape(subtitle)}</p></header>')
