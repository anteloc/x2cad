<!-- Generated contents. Numbers are lines in this file. -->
  - 18: Common MLeader Group Codes
  - 117: MLeader Context Data Group Codes
  - 295: MLeader Leader Node Group Codes
  - 322: MLeader Leader Line Group Codes
<!-- Source starts below. -->

# MLEADER

> AutoCAD 2012 DXF Reference, Chapter 6 "ENTITIES Section"; PDF pages 117-125 (printed pages 109-117).

<!-- PDF page 117 (printed 109) -->

             MLeader entity definitions consist of group codes that are common to all
             MLeader types, followed by codes specific to the type.
<!-- PDF page 118 (printed 110) -->

### Common MLeader Group Codes

            The following group codes apply to all mleaderstyle entity types. In addition
            to the group codes described here, see Common Group Codes for Entities on
            page 61. For information about abbreviations and formatting used in this
            table, see Formatting Conventions in This Reference on page 2.

            Common MLeader Line Group Codes
            Group code                            Description

            340                                   Leader Style Id

            90                                    Property Override Flag

            170                                   LeaderLineType

            91                                    Leade LineColor

            341                                   LeaderLineTypeID

            171                                   LeaderLine Weight

            290                                   Enable Landing

            291                                   Enable Dogleg

            41                                    Dogleg Length

            342                                   Arrowhead ID

            42                                    Arrowhead Size

            172                                   Content Type

            343                                   Text Style ID

            173                                   Text Left Attachment Type

            95                                    Text Right Attachement Type

            174                                   Text Angle Type

            175                                   Text Alignment Type
<!-- PDF page 119 (printed 111) -->

Common MLeader Line Group Codes
Group code                         Description

92                                 Text Color

292                                Enable Frame Text

344                                Block Content ID

93                                 Block Content Color

10                                 Block Content Scale

43                                 Block Content Rotation

176                                Block Content Connection Type

293                                Enable Annotation Scale

94                                 Arrowhead Index

345                                Arrowhead ID

330                                Block AttributerId

177                                Block Attribute Index

44                                 Block Attribute Width

302                                Block Attribute Text String

294                                Text Direction Negative

178                                Text Align in IPE

179                                Text Attachment Point

271                                Text attachment direction for MText con-
                                   tents:
                                   0 = Horizontal
                                   1 = Vertical

272                                Bottom text attachment direction:
<!-- PDF page 120 (printed 112) -->

             Common MLeader Line Group Codes
             Group code                            Description
                                                   9 = Center
                                                   10 = Underline and Center

             273                                   Top text attachment direction:
                                                   9 = Center
                                                   10 = Overline and Center

### MLeader Context Data Group Codes

             The following group codes apply to all mleader entity types’ context data. In
             addition to the group codes described here, see Common Group Codes for
             Entities on page 61. For information about abbreviations and formatting used
             in this table, see Formatting Conventions in This Reference on page 2.

MLeader Context Data group codes
Group code     Description

40             Content Scale

10,20,30       Content Base Position

41             Text Height

140            Arrowhead Size

145            Landing Gap

290            hasMText

304            Default Text Contents

11,21,31       Text Normal Direction

340            Text Style ID

12,22,32       Text Location

13,23,33       Text Direction
<!-- PDF page 121 (printed 113) -->

MLeader Context Data group codes
Group code   Description

42           Text Rotation

43           Text Width

44           Text Height

45           Text Line Spacing Factor

170          Text Line Spacing Style

90           Text Color

171          Text Attachment

172          Text Flow Direction

91           Text Background Color

141          Text Background Scale Factor

92           Text Background Transparency

291          Is Text Background Color On

292          Is Text Background Fill On

173          Text Column Type

293          Use Text Auto Height

142          Text Column Width

143          Text Column Gutter Width

294          Text Column Flow Reversed

144          Text Column Height

295          Text Use Word Break
<!-- PDF page 122 (printed 114) -->

MLeader Context Data group codes
Group code   Description

296          HasBlock

341          Block Content ID

14,24,34     Block Content Normal Direction

15,25,35     Block Content Position

16           Block Content Scale

46           Block Content Rotation

93           Block Content Color

47           Block Transformation Matrix

110          MLeader Plane Origin Point

111          MLeader Plane X-Axis Direction

112          MLeader Plane Y-Axis Direction

297          MLeader Plane Normal Reversed

10,20,30     Vertex

90           Break Point Index

43           Text Width

44           Text Height

45           Text Line Spacing Factor

170          Text Line Spacing Style

90           Text Color

171          Text Attachment
<!-- PDF page 123 (printed 115) -->

MLeader Context Data group codes
Group code   Description

172          Text Flow Direction

91           Text Background Color

141          Text Background Scale Factor

92           Text Background Transparency

291          Is Text Background Color On

292          Is Text Background Fill On

173          Text Column Type

293          Use Text Auto Height

142          Text Column Width

143          Text Column Gutter Width

294          Text Column Flow Reversed

144          Text Column Height

295          Text Use Word Break

296          HasBlock

341          Block Content ID

14,24,34     Block Content Normal Direction

15,25,35     Block Content Position

16           Block Content Scale

46           Block Content Rotation

93           BLock Content Color
<!-- PDF page 124 (printed 116) -->

MLeader Context Data group codes
Group code     Description

47             BLock Transformation Matrix

110            Mleader Plane Origin Point

111            MLeader Plane X-Axis Direction

112            MLeader Plane Y-Axis Direction

297            MLeader Plane Normal Reversed

### MLeader Leader Node Group Codes

             The following group codes apply to all mleader entity types’ leader node. In
             addition to the group codes described here, see Common Group Codes for
             Entities on page 61. For information about abbreviations and formatting used
             in this table, see Formatting Conventions in This Reference on page 2.

             MLeader Leader Node Group Codes
             Group code                           Description

             290                                  Has Set Last Leader Line Point

             291                                  Has Set Dogleg Vector

             10,20,30                             Last Leader Line Point

             11,21,31                             Dogleg Vector

             12,22,32                             Break Start Point

             13,23,33                             Break End Point

             90                                   Leader Branch Index

             40                                   Dogleg Length
<!-- PDF page 125 (printed 117) -->

### MLeader Leader Line Group Codes

             The following group codes apply to all mleader entity types’ leader line. In
             addition to the group codes described here, see Common Group Codes for
             Entities on page 61. For information about abbreviations and formatting used
             in this table, see Formatting Conventions in This Reference on page 2.

             Leader Line Group Codes
             Group code                                 Description

             10,20,30                                   Vertex

             90                                         Break Point Index

             11,21,31                                   Break Start Point

             12,22,32                                   Break End Point

             91                                         Leader Line Index
