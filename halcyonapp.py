# -*- coding: utf-8 -*-
import io
import re
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go

# =====================================================
# GENERAL SETTINGS
# =====================================================

st.set_page_config(
    page_title="HALCYON BEAM MATCHING",
    page_icon="⚛",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #080b12;
    color: #e8edf5;
}
[data-testid="stSidebar"] {
    background-color: #101722;
}
h1,h2,h3 {
    color: #f3f6fb !important;
}
div[data-testid="stMetric"] {
    background: #111b29;
    border: 1px solid #26384f;
    padding: 12px;
    border-radius: 12px;
}
.stButton>button {
    background: #176b87;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

COLORS = [
    "#42d4f4", "#ffb454", "#9b8cff",
    "#55d6a5", "#ff6f91", "#f2df5e",
    "#73a7ff", "#e58bff", "#b7d879",
    "#ff9870", "#7ce0d3", "#d3a6ff",
    "#c4d7e8", "#f08cbd"
]

def plot_style(fig, title, xlabel, ylabel, height=550):
    fig.update_layout(
        title=title,
        paper_bgcolor="#080b12",
        plot_bgcolor="#0d1420",
        font=dict(color="white", family="Arial"),
        height=height,
        margin=dict(l=55, r=25, t=65, b=55),
        legend=dict(
            bgcolor="rgba(10,16,26,.75)",
            bordercolor="#26384f",
            borderwidth=1
        ),
        hovermode="x unified"
    )
    fig.update_xaxes(title=xlabel, gridcolor="#253246")
    fig.update_yaxes(title=ylabel, gridcolor="#253246")
    return fig

def parse_xy(raw):
    rows = []
    for line in raw.strip().splitlines():
        parts = re.split(r"[,;\t ]+", line.strip())
        if len(parts) >= 2:
            try:
                rows.append((float(parts[0]), float(parts[1])))
            except ValueError:
                continue
    if not rows:
        return None
    return pd.DataFrame(rows, columns=["X", "Y"]).sort_values("X")

def difference(a, b):
    if a == 0:
        return np.nan
    return (b-a)/abs(a)*100

# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div style="
background:linear-gradient(120deg,#111d2d,#102b3a);
padding:25px;
border:1px solid #29455c;
border-radius:15px;">
<h1>⚛ HALCYON BEAM MATCHING</h1>
<p>Dosimetric Equivalence Between Two Halcyon Linear Accelerators</p>
<p>H1: Reference Machine | H2: Comparison Machine</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("CONTROL PANEL")

    chapter = st.radio(
        "SELECT CHAPTER",
        [
            "01 - Machine Verification",
            "02 - Dosimetric Parameters",
            "03 - PDD Matching",
            "04 - Beam Profile Matching",
            "05 - Output Factors",
            "06 - Clinical Validation"
        ]
    )

    st.divider()

    H1 = st.text_input("Reference machine", "Halcyon 1")
    H2 = st.text_input("Comparison machine", "Halcyon 2")

# =====================================================
# PART 1 - MACHINE VERIFICATION
# =====================================================

if chapter.startswith("01"):

    st.header("01 | MACHINE VERIFICATION")

    st.info(
        "Verify each machine independently against its "
        "approved reference values before beam matching."
    )

    tests = [
        ("Output", "%"),
        ("PDD(10)", "%"),
        ("TPR20,10", ""),
        ("dmax", "mm"),
        ("Flatness X", "%"),
        ("Flatness Y", "%"),
        ("Symmetry X", "%"),
        ("Symmetry Y", "%"),
        ("MLC Transmission", "%"),
        ("DLG", "mm")
    ]

    results = []

    for i, (parameter, unit) in enumerate(tests):

        with st.expander(parameter):

            c1,c2,c3,c4 = st.columns(4)

            reference = c1.number_input(
                "Reference",
                value=0.0,
                key=f"ref{i}"
            )

            value1 = c2.number_input(
                H1,
                value=0.0,
                key=f"v1_{i}"
            )

            value2 = c3.number_input(
                H2,
                value=0.0,
                key=f"v2_{i}"
            )

            tolerance = c4.number_input(
                "Tolerance",
                value=1.0,
                min_value=0.0,
                key=f"tol{i}"
            )

            results.append({
                "Parameter": parameter,
                "Unit": unit,
                "Reference": reference,
                H1: value1,
                H2: value2,
                f"{H1} Difference": value1-reference,
                f"{H2} Difference": value2-reference,
                f"{H1} Status":
                    "PASS" if abs(value1-reference)<=tolerance else "FAIL",
                f"{H2} Status":
                    "PASS" if abs(value2-reference)<=tolerance else "FAIL"
            })

    df = pd.DataFrame(results)

    st.subheader("Verification Results")
    st.dataframe(df, use_container_width=True, hide_index=True)

# =====================================================
# PART 2 - DOSIMETRIC PARAMETERS
# =====================================================

elif chapter.startswith("02"):

    st.header("02 | DOSIMETRIC PARAMETERS COMPARISON")

    parameters = [
        ("Output", "cGy/MU"),
        ("PDD(10)", "%"),
        ("TPR20,10", ""),
        ("dmax", "mm"),
        ("Flatness X", "%"),
        ("Flatness Y", "%"),
        ("Symmetry X", "%"),
        ("Symmetry Y", "%"),
        ("Penumbra X", "mm"),
        ("Penumbra Y", "mm"),
        ("MLC Transmission", "%"),
        ("DLG", "mm")
    ]

    rows = []

    for i,(parameter,unit) in enumerate(parameters):

        c1,c2,c3,c4 = st.columns(4)

        c1.write(f"**{parameter}**")
        c2.caption(unit)

        v1 = c3.number_input(
            H1, value=0.0, key=f"par1{i}"
        )

        v2 = c4.number_input(
            H2, value=0.0, key=f"par2{i}"
        )

        rows.append({
            "Parameter": parameter,
            "Unit": unit,
            H1: v1,
            H2: v2,
            "Absolute Difference": v2-v1,
            "Relative Difference (%)": difference(v1,v2)
        })

    df = pd.DataFrame(rows)

    st.dataframe(df, use_container_width=True, hide_index=True)

    st.download_button(
        "Download CSV",
        df.to_csv(index=False).encode("utf-8-sig"),
        "Dosimetric_Parameters.csv"
    )

# =====================================================
# PART 3 - PDD MATCHING
# =====================================================

elif chapter.startswith("03"):

    st.header("03 | PDD MATCHING")

    st.write(
        "SSD 90 cm: 14 fields in one graph. "
        "SSD 100 cm: 12 fields in one graph."
    )

    fields90 = [
        "2x2","3x3","4x4","5x5","6x6","8x8",
        "10x10","12x12","14x14","16x16",
        "18x18","20x20","24x24","28x28"
    ]

    fields100 = [
        "2x2","3x3","4x4","5x5","6x6",
        "8x8","10x10","12x12","15x15",
        "20x20","24x24","28x28"
    ]

    for SSD, fields in [(90,fields90),(100,fields100)]:

        st.subheader(f"SSD = {SSD} cm")

        fig = go.Figure()

        for i,field in enumerate(fields):

            with st.expander(f"Field {field}"):

                c1,c2 = st.columns(2)

                raw1 = c1.text_area(
                    f"{H1} - Depth,PDD",
                    key=f"pdd1_{SSD}_{i}"
                )

                raw2 = c2.text_area(
                    f"{H2} - Depth,PDD",
                    key=f"pdd2_{SSD}_{i}"
                )

            d1 = parse_xy(raw1)
            d2 = parse_xy(raw2)

            if d1 is not None:
                fig.add_trace(go.Scatter(
                    x=d1.X,
                    y=d1.Y,
                    mode="lines",
                    name=f"{field} - H1",
                    line=dict(color=COLORS[i],width=2)
                ))

            if d2 is not None:
                fig.add_trace(go.Scatter(
                    x=d2.X,
                    y=d2.Y,
                    mode="lines",
                    name=f"{field} - H2",
                    line=dict(
                        color=COLORS[i],
                        width=2,
                        dash="dash"
                    )
                ))

        plot_style(
            fig,
            f"PDD Comparison - SSD {SSD} cm",
            "Depth in water (cm)",
            "PDD (%)",
            650
        )

        st.plotly_chart(fig,use_container_width=True)

# =====================================================
# PART 4 - BEAM PROFILE MATCHING
# =====================================================

elif chapter.startswith("04"):

    st.header("04 | BEAM PROFILE MATCHING")

    depths = [1.5,5,10,15,20]

    fields = [
        "2x2",
        "6x6",
        "10x10",
        "20x20",
        "28x28"
    ]

    for depth in depths:

        st.subheader(f"Depth = {depth} cm")

        fig = go.Figure()

        for i,field in enumerate(fields):

            with st.expander(f"Field {field}"):

                c1,c2 = st.columns(2)

                raw1 = c1.text_area(
                    f"{H1} - X,Dose",
                    key=f"profile1_{depth}_{i}"
                )

                raw2 = c2.text_area(
                    f"{H2} - X,Dose",
                    key=f"profile2_{depth}_{i}"
                )

            d1 = parse_xy(raw1)
            d2 = parse_xy(raw2)

            if d1 is not None:
                fig.add_trace(go.Scatter(
                    x=d1.X,
                    y=d1.Y,
                    mode="lines",
                    name=f"{field} - H1",
                    line=dict(color=COLORS[i],width=2)
                ))

            if d2 is not None:
                fig.add_trace(go.Scatter(
                    x=d2.X,
                    y=d2.Y,
                    mode="lines",
                    name=f"{field} - H2",
                    line=dict(
                        color=COLORS[i],
                        width=2,
                        dash="dash"
                    )
                ))

        plot_style(
            fig,
            f"Beam Profile - Depth {depth} cm",
            "Lateral Position (mm)",
            "Relative Dose (%)",
            560
        )

        st.plotly_chart(fig,use_container_width=True)

# =====================================================
# PART 5 - OUTPUT FACTORS
# =====================================================

elif chapter.startswith("05"):

    st.header("05 | OUTPUT FACTORS MATCHING")

    fields = [
        "2x2","3x3","4x4","5x5","6x6",
        "8x8","10x10","12x12","15x15",
        "20x20","24x24","28x28"
    ]

    values1 = []
    values2 = []

    for i,field in enumerate(fields):

        c1,c2,c3 = st.columns(3)

        c1.write(f"**Field {field} cm²**")

        v1 = c2.number_input(
            f"{H1} OF",
            value=0.0,
            format="%.5f",
            key=f"of1{i}"
        )

        v2 = c3.number_input(
            f"{H2} OF",
            value=0.0,
            format="%.5f",
            key=f"of2{i}"
        )

        values1.append(v1)
        values2.append(v2)

    df = pd.DataFrame({
        "Field Size": fields,
        H1: values1,
        H2: values2,
        "Difference (%)": [
            difference(a,b)
            for a,b in zip(values1,values2)
        ]
    })

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=fields,
        y=values1,
        mode="lines+markers",
        name=H1,
        line=dict(color="#42d4f4",width=3)
    ))

    fig.add_trace(go.Scatter(
        x=fields,
        y=values2,
        mode="lines+markers",
        name=H2,
        line=dict(color="#ffb454",width=3,dash="dash")
    ))

    plot_style(
        fig,
        "OUTPUT FACTORS COMPARISON",
        "Field Size (cm²)",
        "Output Factor",
        550
    )

    st.plotly_chart(fig,use_container_width=True)

    st.dataframe(df,use_container_width=True,hide_index=True)

# =====================================================
# PART 6 - CLINICAL VALIDATION
# =====================================================

elif chapter.startswith("06"):

    st.header("06 | CLINICAL VALIDATION")

    technique = st.radio(
        "Treatment Technique",
        [
            "Breast - IMRT",
            "Prostate - VMAT"
        ],
        horizontal=True
    )

    if technique.startswith("Breast"):

        parameters = [
            ("PTV","D95","%"),
            ("PTV","D98","%"),
            ("PTV","D2","%"),
            ("PTV","V95","%"),
            ("Heart","Dmean","Gy"),
            ("Heart","Dmax","Gy"),
            ("Ipsilateral Lung","Dmean","Gy"),
            ("Ipsilateral Lung","V5","%"),
            ("Ipsilateral Lung","V10","%"),
            ("Ipsilateral Lung","V20","%"),
            ("Ipsilateral Lung","V30","%"),
            ("Contralateral Lung","Dmean","Gy"),
            ("Boost","D95","%")
        ]

    else:

        parameters = [
            ("PTV","D95","%"),
            ("PTV","D98","%"),
            ("PTV","D2","%"),
            ("PTV","V95","%"),
            ("Rectum","Dmean","Gy"),
            ("Rectum","V40","%"),
            ("Rectum","V60","%"),
            ("Rectum","V65","%"),
            ("Bladder","Dmean","Gy"),
            ("Bladder","V40","%"),
            ("Bladder","V60","%"),
            ("Femoral Head L","Dmean","Gy"),
            ("Femoral Head R","Dmean","Gy"),
            ("Bowel","Dmax","Gy"),
            ("Bowel","V45","%")
        ]

    st.write("Enter DVH values extracted from Eclipse TPS.")

    prescription = st.text_input(
        "Prescription",
        "Example: 50 Gy / 25 fractions"
    )

    algorithm = st.text_input(
        "TPS / Dose Algorithm",
        "Eclipse - Specify algorithm and version"
    )

    rows = []

    for i,(organ,metric,unit) in enumerate(parameters):

        c1,c2,c3,c4 = st.columns(4)

        c1.write(f"**{organ} - {metric}**")
        c1.caption(unit)

        v1 = c2.number_input(
            H1,
            value=0.0,
            key=f"clinical1{i}"
        )

        v2 = c3.number_input(
            H2,
            value=0.0,
            key=f"clinical2{i}"
        )

        d = difference(v1,v2)

        c4.metric(
            "Difference (%)",
            "—" if pd.isna(d) else f"{d:.2f}%"
        )

        rows.append({
            "Technique":technique,
            "Prescription":prescription,
            "Algorithm":algorithm,
            "Organ":organ,
            "Metric":metric,
            "Unit":unit,
            H1:v1,
            H2:v2,
            "Absolute Difference":v2-v1,
            "Relative Difference (%)":d
        })

    clinical_df = pd.DataFrame(rows)

    st.subheader("Clinical Comparison Results")

    st.dataframe(
        clinical_df,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Clinical interpretation must use approved target and OAR "
        "constraints. A relative difference alone is not a clinical "
        "acceptance criterion."
    )

# =====================================================
# END
# =====================================================

st.markdown("---")

st.caption(
    "HALCYON BEAM MATCHING | "
    "Dosimetric Equivalence Assessment | "
    "Research Tool"
)
