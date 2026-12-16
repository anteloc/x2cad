# POLYLINE

> AutoCAD 2012 DXF Reference, Chapter 6 "ENTITIES Section"; PDF pages 131-134 (printed pages 123-126).

<!-- PDF page 131 (printed 123) -->

             The following group codes apply to polyline entities. In addition to the group
             codes described here, see Common Group Codes for Entities on page 61. For
<!-- PDF page 132 (printed 124) -->

             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

Polyline group codes
Group code         Description

100                Subclass marker (AcDb2dPolyline or AcDb3dPolyline)

66                 Obsolete; formerly an “entities follow flag” (optional; ignore if present)

10                 DXF: always 0
                   APP: a “dummy” point; the X and Y values are always 0, and the Z value is the polyline's
                   elevation (in OCS when 2D, WCS when 3D)

20                 DXF: always 0

30                 DXF: polyline's elevation (in OCS when 2D; WCS when 3D)

39                 Thickness (optional; default = 0)

70                 Polyline flag (bit-coded; default = 0):
                   1 = This is a closed polyline (or a polygon mesh closed in the M direction)
                   2 = Curve-fit vertices have been added
                   4 = Spline-fit vertices have been added
                   8 = This is a 3D polyline
                   16 = This is a 3D polygon mesh
                   32 = The polygon mesh is closed in the N direction
                   64 = The polyline is a polyface mesh
                   128 = The linetype pattern is generated continuously around the vertices of this polyline

40                 Default start width (optional; default = 0)

41                 Default end width (optional; default = 0)

71                 Polygon mesh M vertex count (optional; default = 0)

72                 Polygon mesh N vertex count (optional; default = 0)

73                 Smooth surface M density (optional; default = 0)

74                 Smooth surface N density (optional; default = 0)

75                 Curves and smooth surface type (optional; default = 0); integer codes, not bit-coded:
<!-- PDF page 133 (printed 125) -->

Polyline group codes
Group code          Description
                    0 = No smooth surface fitted
                    5 = Quadratic B-spline surface
                    6 = Cubic B-spline surface
                    8 = Bezier surface

210                 Extrusion direction (optional; default = 0, 0, 1)
                    DXF: X value; APP: 3D vector

220, 230            DXF: Y and Z values of extrusion direction (optional)

             Xdata with the "AUTOCAD_POSTSCRIPT_FIGURE" application ID may follow a
             polyline entity. This contains information related to PostScript images and
             PostScript fill information.

### Polyface Meshes

             A polyface mesh is represented in DXF as a variant of a polyline entity. The
             polyline header is identified as introducing a polyface mesh by the presence
             of the 64 bit in the polyline flags (70) group. The 71 group specifies the number
             of vertices in the mesh, and the 72 group specifies the number of faces.
             Although these counts are correct for all meshes created with the PFACE
             command, applications are not required to place correct values in these fields.
             Following the polyline header is a sequence of vertex entities that specify the
             vertex coordinates, followed by faces that compose the mesh.
             The AutoCAD entity structure imposes a limit on the number of vertices that
             a given face entity can specify. You can represent more complex polygons by
             decomposing them into triangular wedges. Their edges should be made
             invisible to prevent visible artifacts of this subdivision from being drawn. The
             PFACE command performs this subdivision automatically, but when
             applications generate polyface meshes directly, the applications must do this
             themselves. The number of vertices per face is the key parameter in this
             subdivision process. The PFACEVMAX system variable provides an application
             with the number of vertices per face entity. This value is read-only and is set
             to 4.
             Polyface meshes created with the PFACE command are always generated with
             all the vertex coordinate entities first, followed by the face definition entities.
             The code within AutoCAD that processes polyface meshes requires this
             ordering. Programs that generate polyface meshes in DXF should generate all
<!-- PDF page 134 (printed 126) -->

             the vertices, and then all the faces. However, programs that read polyface
             meshes from DXF should be tolerant of odd vertex and face ordering.
