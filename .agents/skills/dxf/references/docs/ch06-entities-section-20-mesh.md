# MESH

> AutoCAD 2012 DXF Reference, Chapter 6 "ENTITIES Section"; PDF pages 111-112 (printed pages 103-104).

<!-- PDF page 111 (printed 103) -->

             The following group codes apply to the mesh entity. In addition to the group
             codes described here, see Common Group Codes for Entities on page 61. For
             information about abbreviations and formatting used in this table, see
             Formatting Conventions in This Reference on page 2.

             Mesh group codes
             Group code           Description

             100                  Subclass marker (AcDbSubDMesh)

             71                   Version number
<!-- PDF page 112 (printed 104) -->

           Mesh group codes
           Group code     Description

           72             "Blend Crease" property
                          0 = Turn off
                          1 = Turn on

           91             Number of subdivision level

           92             Vertex count of level 0

           10             Vertex position

           93             Size of face list of level 0

           90             Face list item

           94             Edge count of level 0

           90             Vertex index of each edge

           95             Edge crease count of level 0

           140            Edge create value

           90             Count of sub-entity which property has been overridden

           91             Sub-entity marker

           92             Count of property was overridden

           90             Property type
                          0 = Color
                          1 = Material
                          2 = Transparency
                          3 = Material mapper
