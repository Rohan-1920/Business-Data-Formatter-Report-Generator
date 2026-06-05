"""Streamlit chart gallery component."""

from __future__ import annotations

import streamlit as st

from business_data_formatter.models.chart_models import ChartGenerationResult


def render_chart_gallery(result: ChartGenerationResult) -> None:
    """Display generated charts in a responsive grid."""
    if result.warnings:
        for warning in result.warnings:
            st.warning(warning)

    if not result.artifacts:
        st.info("Is dataset ke liye koi suitable chart nahi bana.")
        return

    st.caption(f"{len(result.artifacts)} chart(s) generated in {result.duration_ms:.0f} ms")

    columns = st.columns(2)
    for index, artifact in enumerate(result.artifacts):
        target = columns[index % 2]
        with target:
            st.markdown(f"**{artifact.spec.title}**")
            st.caption(
                f"{artifact.spec.chart_type.value.upper()} | "
                f"{artifact.spec.x_column or '-'} → {artifact.spec.y_column or 'count'}"
            )
            if artifact.image_bytes:
                st.image(artifact.image_bytes, width="stretch")
