"""
Carport 4 x 4 m, Hoehe 5 m  –  Stahlkonstruktion S235
=======================================================
Standort : Chemnitz, Bonhoefferstrasse 09116
           Windzone 1 (Sachsen, Binnenland)
           Gelaendekategorie II (Vorortlage)
           Schneezone 2 (Mittleres Bergland, ~310 m NN)

Windlastberechnung nach EN 1991-1-4 / DIN EN 1991-1-4/NA:
  v_b,0 = 22.5 m/s  (WZ 1)
  q_b   = 0.5 * 1.25 * 22.5^2 / 1000 = 0.316 kN/m^2
  c_e(5m, GK II) = 1.58  -->  q_p = 0.50 kN/m^2

  Windwärtige Stützen (X=0):  w = q_p * c_pe,w * b_trib = 0.50 * 0.8 * 2.0 = 0.80 kN/m
  Leewärtige Stützen (X=4):   w = q_p * c_pe,l * b_trib = 0.50 * 0.5 * 2.0 = 0.50 kN/m
  Dach (Sog Zone H):          w = q_p * c_pe,h            = 0.50 * 0.7       = 0.35 kN/m² (aufwärts)

Schneelastberechnung nach EN 1991-1-3 / DIN EN 1991-1-3/NA:
  Schneezone 2, A = 310 m NN:  s_k = 0.85 kN/m^2
  Formbeiwert Flachdach:        mu_1 = 0.8
  Schneelast:                   s    = 0.8 * 0.85 = 0.68 kN/m^2

Koordinatensystem (Z zeigt nach unten):
  Fusspunkte: Z = 5.0 m (Boden)
  Dachknoten: Z = 0.0 m (oben)

Knotenplan:
  Fuss: 1(0,0,5)  2(4,0,5)  3(4,4,5)  4(0,4,5)
  Kopf: 5(0,0,0)  6(4,0,0)  7(4,4,0)  8(0,4,0)

Lastfälle:
  LC1 – Eigengewicht (G)
  LC2 – Wind in X-Richtung (Q_W)
  LC3 – Schneelast (Q_S)
"""

from dlubal.api import rfem

API_KEY = "YOUR_API_KEY_HERE"

# ── Kennwerte ──────────────────────────────────────────────────────────────────
RIGID        = 1e15     # Starre Einspannung [kN/m bzw. kNm/rad]
W_WINDWARD   = 0.80     # Windlast windwärtige Stützen [kN/m]
W_LEEWARD    = 0.50     # Windlast leewärtige Stützen [kN/m]
W_ROOF_WIND  = -0.35    # Windsog Dach (aufwärts = neg. Z bei Z-down) [kN/m²]
W_SNOW       =  0.68    # Schneelast (abwärts = pos. Z bei Z-down) [kN/m²]

# ── Strukturobjekte ────────────────────────────────────────────────────────────
structural_objects = [

    # Werkstoff
    rfem.structure_core.Material(
        no=1,
        name="S235",
        comment="Baustahl S235 nach EN 10025",
    ),

    # Querschnitte
    rfem.structure_core.CrossSection(
        no=1, name="HEA 140", material=1,
        comment="Stuetzen HEA 140 – 5.0 m",
    ),
    rfem.structure_core.CrossSection(
        no=2, name="IPE 160", material=1,
        comment="Dachtraeger IPE 160 – 4.0 m Spannweite",
    ),

    # Plattendicke für Dachhaut (Trapezblech t = 1.5 mm)
    rfem.structure_core.Thickness(
        no=1,
        type="TYPE_UNIFORM",
        material=1,
        uniform_thickness=0.0015,
        comment="Trapezblech t = 1.5 mm",
    ),

    # ── Knoten – Fusspunkte (Z = 5.0 m, Boden) ──────────────────────────────
    rfem.structure_core.Node(no=1, coordinate_1=0.0, coordinate_2=0.0, coordinate_3=5.0, comment="Stuetze A – Fuss"),
    rfem.structure_core.Node(no=2, coordinate_1=4.0, coordinate_2=0.0, coordinate_3=5.0, comment="Stuetze B – Fuss"),
    rfem.structure_core.Node(no=3, coordinate_1=4.0, coordinate_2=4.0, coordinate_3=5.0, comment="Stuetze C – Fuss"),
    rfem.structure_core.Node(no=4, coordinate_1=0.0, coordinate_2=4.0, coordinate_3=5.0, comment="Stuetze D – Fuss"),

    # ── Knoten – Dachebene (Z = 0.0 m, oben) ────────────────────────────────
    rfem.structure_core.Node(no=5, coordinate_1=0.0, coordinate_2=0.0, coordinate_3=0.0, comment="Stuetze A – Kopf"),
    rfem.structure_core.Node(no=6, coordinate_1=4.0, coordinate_2=0.0, coordinate_3=0.0, comment="Stuetze B – Kopf"),
    rfem.structure_core.Node(no=7, coordinate_1=4.0, coordinate_2=4.0, coordinate_3=0.0, comment="Stuetze C – Kopf"),
    rfem.structure_core.Node(no=8, coordinate_1=0.0, coordinate_2=4.0, coordinate_3=0.0, comment="Stuetze D – Kopf"),

    # ── Linien – Stuetzen ────────────────────────────────────────────────────
    rfem.structure_core.Line(no=1, definition_nodes=[1, 5], comment="Stuetze A"),
    rfem.structure_core.Line(no=2, definition_nodes=[2, 6], comment="Stuetze B"),
    rfem.structure_core.Line(no=3, definition_nodes=[3, 7], comment="Stuetze C"),
    rfem.structure_core.Line(no=4, definition_nodes=[4, 8], comment="Stuetze D"),

    # ── Linien – Dachtraeger (umlaufend) ─────────────────────────────────────
    rfem.structure_core.Line(no=5, definition_nodes=[5, 6], comment="Dachtraeger vorne  (Y=0)"),
    rfem.structure_core.Line(no=6, definition_nodes=[6, 7], comment="Dachtraeger rechts (X=4)"),
    rfem.structure_core.Line(no=7, definition_nodes=[7, 8], comment="Dachtraeger hinten (Y=4)"),
    rfem.structure_core.Line(no=8, definition_nodes=[8, 5], comment="Dachtraeger links  (X=0)"),

    # ── Staebe – Stuetzen ────────────────────────────────────────────────────
    rfem.structure_core.Member(no=1, line=1, cross_section_start=1, comment="Stuetze A – HEA 140"),
    rfem.structure_core.Member(no=2, line=2, cross_section_start=1, comment="Stuetze B – HEA 140"),
    rfem.structure_core.Member(no=3, line=3, cross_section_start=1, comment="Stuetze C – HEA 140"),
    rfem.structure_core.Member(no=4, line=4, cross_section_start=1, comment="Stuetze D – HEA 140"),

    # ── Staebe – Dachtraeger ─────────────────────────────────────────────────
    rfem.structure_core.Member(no=5, line=5, cross_section_start=2, comment="Dachtraeger vorne  – IPE 160"),
    rfem.structure_core.Member(no=6, line=6, cross_section_start=2, comment="Dachtraeger rechts – IPE 160"),
    rfem.structure_core.Member(no=7, line=7, cross_section_start=2, comment="Dachtraeger hinten – IPE 160"),
    rfem.structure_core.Member(no=8, line=8, cross_section_start=2, comment="Dachtraeger links  – IPE 160"),

    # ── Lagerung – alle 4 Fusspunkte eingespannt ─────────────────────────────
    rfem.types_for_nodes.NodalSupport(
        no=1, nodes=[1, 2, 3, 4],
        spring_x=RIGID, spring_y=RIGID, spring_z=RIGID,
        rotational_restraint_x=RIGID, rotational_restraint_y=RIGID, rotational_restraint_z=RIGID,
        comment="Einspannung Fusspunkte (6 DOF gesperrt)",
    ),

    # ── Dachflaeche (Trapezblech) ─────────────────────────────────────────────
    rfem.structure_core.Surface(
        no=1,
        geometry="GEOMETRY_PLANE",
        boundary_lines=[5, 6, 7, 8],
        type="TYPE_STANDARD",
        thickness=1,
        material=1,
        comment="Dachflaeche – Trapezblech 1.5 mm / S235",
    ),

    # ── Bemassung (3 Abmessungen an den Fusspunkten) ─────────────────────────
    # Breite: Knoten 1 (0,0,5) → 2 (4,0,5) = 4.0 m in X
    rfem.guide_objects.Dimension(
        no=1,
        type=rfem.guide_objects.Dimension.TYPE_LINEAR,
        linear_reference=rfem.guide_objects.Dimension.LINEAR_REFERENCE_PROJECTION_IN_X,
        linear_plane=rfem.guide_objects.Dimension.LINEAR_PLANE_FIRST,
        dimension_line_offset=0.8,
        linear_reference_table=rfem.guide_objects.Dimension.LinearReferenceTable(rows=[
            rfem.guide_objects.Dimension.LinearReferenceTableRow(
                no=1,
                reference_object_type=rfem.guide_objects.Dimension.LinearReferenceTableRow.REFERENCE_OBJECT_TYPE_NODE,
                reference_object=1,
            ),
            rfem.guide_objects.Dimension.LinearReferenceTableRow(
                no=2,
                reference_object_type=rfem.guide_objects.Dimension.LinearReferenceTableRow.REFERENCE_OBJECT_TYPE_NODE,
                reference_object=2,
            ),
        ]),
        comment="Breite 4.0 m",
    ),
    # Laenge: Knoten 2 (4,0,5) → 3 (4,4,5) = 4.0 m in Y
    rfem.guide_objects.Dimension(
        no=2,
        type=rfem.guide_objects.Dimension.TYPE_LINEAR,
        linear_reference=rfem.guide_objects.Dimension.LINEAR_REFERENCE_PROJECTION_IN_Y,
        linear_plane=rfem.guide_objects.Dimension.LINEAR_PLANE_FIRST,
        dimension_line_offset=0.8,
        linear_reference_table=rfem.guide_objects.Dimension.LinearReferenceTable(rows=[
            rfem.guide_objects.Dimension.LinearReferenceTableRow(
                no=1,
                reference_object_type=rfem.guide_objects.Dimension.LinearReferenceTableRow.REFERENCE_OBJECT_TYPE_NODE,
                reference_object=2,
            ),
            rfem.guide_objects.Dimension.LinearReferenceTableRow(
                no=2,
                reference_object_type=rfem.guide_objects.Dimension.LinearReferenceTableRow.REFERENCE_OBJECT_TYPE_NODE,
                reference_object=3,
            ),
        ]),
        comment="Laenge 4.0 m",
    ),
    # Hoehe: Knoten 1 (0,0,5) → 5 (0,0,0) = 5.0 m in Z
    rfem.guide_objects.Dimension(
        no=3,
        type=rfem.guide_objects.Dimension.TYPE_LINEAR,
        linear_reference=rfem.guide_objects.Dimension.LINEAR_REFERENCE_PROJECTION_IN_Z,
        linear_plane=rfem.guide_objects.Dimension.LINEAR_PLANE_FIRST,
        dimension_line_offset=0.8,
        linear_reference_table=rfem.guide_objects.Dimension.LinearReferenceTable(rows=[
            rfem.guide_objects.Dimension.LinearReferenceTableRow(
                no=1,
                reference_object_type=rfem.guide_objects.Dimension.LinearReferenceTableRow.REFERENCE_OBJECT_TYPE_NODE,
                reference_object=1,
            ),
            rfem.guide_objects.Dimension.LinearReferenceTableRow(
                no=2,
                reference_object_type=rfem.guide_objects.Dimension.LinearReferenceTableRow.REFERENCE_OBJECT_TYPE_NODE,
                reference_object=5,
            ),
        ]),
        comment="Hoehe 5.0 m",
    ),
]

# ── Berechnungseinstellungen + Lastfälle ──────────────────────────────────────
load_cases = [
    # Statische Berechnungseinstellung (geometrisch linear, 1x verwendet)
    rfem.loading.StaticAnalysisSettings(
        no=1,
        name="Geometrisch linear",
        analysis_type="ANALYSIS_TYPE_GEOMETRICALLY_LINEAR",
        comment="Lineare Berechnung fuer alle Lastfaelle",
    ),

    rfem.loading.LoadCase(
        no=1,
        name="LC1 – Eigengewicht",
        analysis_type="ANALYSIS_TYPE_STATIC_ANALYSIS",
        static_analysis_settings=1,
        action_category="ACTION_CATEGORY_PERMANENT_G",
        self_weight_active=True,
        self_weight_factor_z=1.0,
        comment="Staendige Last – Eigengewicht Tragwerk",
    ),
    rfem.loading.LoadCase(
        no=2,
        name="LC2 – Wind X  (Chemnitz WZ1, q_p=0.50 kN/m²)",
        analysis_type="ANALYSIS_TYPE_STATIC_ANALYSIS",
        static_analysis_settings=1,
        action_category="ACTION_CATEGORY_WIND_QW",
        comment="Windlast +X nach EN 1991-1-4/NA, Windzone 1, GK II",
    ),
    rfem.loading.LoadCase(
        no=3,
        name="LC3 – Schnee (Chemnitz SZ2, s=0.68 kN/m²)",
        analysis_type="ANALYSIS_TYPE_STATIC_ANALYSIS",
        static_analysis_settings=1,
        action_category="ACTION_CATEGORY_SNOW_ICE_LOADS_QS",
        comment="Schneelast nach EN 1991-1-3/NA, mu1=0.8, s_k=0.85 kN/m²",
    ),
]

# ── Einzellasten ───────────────────────────────────────────────────────────────
loads = [
    # LC2 – Windlast auf windwaertige Stuetzen A+D (X=0, Member 1+4)
    rfem.loads.MemberLoad(
        no=1,
        load_case=2,
        members=[1, 4],
        load_type="LOAD_TYPE_FORCE",
        load_distribution="LOAD_DISTRIBUTION_UNIFORM",
        load_direction="LOAD_DIRECTION_GLOBAL_X_OR_USER_DEFINED_U_TRUE_LENGTH",
        magnitude=W_WINDWARD,
        comment=f"Wind windwaerts +X: {W_WINDWARD:.2f} kN/m",
    ),
    # LC2 – Windlast auf leewärtige Stuetzen B+C (X=4, Member 2+3)
    rfem.loads.MemberLoad(
        no=2,
        load_case=2,
        members=[2, 3],
        load_type="LOAD_TYPE_FORCE",
        load_distribution="LOAD_DISTRIBUTION_UNIFORM",
        load_direction="LOAD_DIRECTION_GLOBAL_X_OR_USER_DEFINED_U_TRUE_LENGTH",
        magnitude=W_LEEWARD,
        comment=f"Wind leewaerts (Sog) +X: {W_LEEWARD:.2f} kN/m",
    ),
    # LC2 – Windsog auf Dachflaeche (aufwaerts = neg. Z)
    rfem.loads.SurfaceLoad(
        no=1,
        load_case=2,
        surfaces=[1],
        load_type="LOAD_TYPE_FORCE",
        load_distribution="LOAD_DISTRIBUTION_UNIFORM",
        load_direction="LOAD_DIRECTION_GLOBAL_Z_OR_USER_DEFINED_W_TRUE_LENGTH",
        uniform_magnitude=W_ROOF_WIND,
        comment=f"Windsog Dach: {W_ROOF_WIND:.2f} kN/m² (neg.=aufwaerts)",
    ),
    # LC3 – Schneelast auf Dachflaeche (abwaerts = pos. Z)
    rfem.loads.SurfaceLoad(
        no=2,
        load_case=3,
        surfaces=[1],
        load_type="LOAD_TYPE_FORCE",
        load_distribution="LOAD_DISTRIBUTION_UNIFORM",
        load_direction="LOAD_DIRECTION_GLOBAL_Z_OR_USER_DEFINED_W_TRUE_LENGTH",
        uniform_magnitude=W_SNOW,
        comment=f"Schneelast: {W_SNOW:.2f} kN/m²",
    ),
]

# ── Modell erstellen ───────────────────────────────────────────────────────────
with rfem.Application(api_key_value=API_KEY) as rfem_app:
    rfem_app.close_all_models(save_changes=False)
    rfem_app.create_model(name="Carport_4x4x5_S235")
    rfem_app.delete_all_objects()

    rfem_app.create_object_list(structural_objects)
    rfem_app.create_object_list(load_cases)
    rfem_app.create_object_list(loads)

    # Modell speichern (damit Carport_berechnen.py es direkt oeffnen kann)
    rfem_app.save_model(path=r"C:\Users\maxgu\OneDrive\Dokumente\Privat\API Dlubal\Carport_4x4x5_S235.rf6")

    print("=" * 55)
    print("  Carport 4x4x5 – Chemnitz – erfolgreich erstellt")
    print("=" * 55)
    print("  Stuetzen     : HEA 140 / S235  (eingespannt)")
    print("  Dachtraeger  : IPE 160 / S235")
    print("  Dachflaeche  : Trapezblech t=1.5 mm")
    print()
    print("  Lastfaelle:")
    print(f"  LC1 Eigengewicht")
    print(f"  LC2 Wind   – windwaerts {W_WINDWARD:.2f} kN/m | leewaerts {W_LEEWARD:.2f} kN/m")
    print(f"             – Dachsog {W_ROOF_WIND:.2f} kN/m²")
    print(f"  LC3 Schnee – {W_SNOW:.2f} kN/m²")
    print("=" * 55)

    # ── Berechnung nur LC1 Eigengewicht ───────────────────────────────────────
    print("\n  Starte Berechnung LC1 (Eigengewicht)...")
    lc1_id = rfem.ObjectId(
        no=1,
        object_type=rfem.OBJECT_TYPE_LOAD_CASE,
    )
    result = rfem_app.calculate_specific(loadings=[lc1_id], skip_warnings=True)
    print(f"  Berechnung abgeschlossen – Status: {result}")
    print("=" * 55)
