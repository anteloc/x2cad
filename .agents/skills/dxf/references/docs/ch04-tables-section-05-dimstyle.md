# DIMSTYLE

> AutoCAD 2012 DXF Reference, Chapter 4 "TABLES Section"; PDF pages 47-51 (printed pages 39-43).

<!-- PDF page 47 (printed 39) -->

             The following group codes apply to DIMSTYLE symbol table entries. The
             DIMSTYLE system variables are described in “System Variables,” in the
             Command Reference. In addition to the group codes described here, see Common
             Group Codes for Symbol Table Entries on page 37. For information about
<!-- PDF page 48 (printed 40) -->

             abbreviations and formatting used in this table, see Formatting Conventions
             in This Reference on page 2.

DIMSTYLE group codes
Group code    Description

100           Subclass marker (AcDbDimStyleTableRecord)

2             Dimension style name

70            Standard flag values (bit-coded values):
              16 = If set, table entry is externally dependent on an xref
              32 = If both this bit and bit 16 are set, the externally dependent xref has been successfully re-
              solved
              64 = If set, the table entry was referenced by at least one entity in the drawing the last time
              the drawing was edited. (This flag is for the benefit of AutoCAD commands. It can be ignored
              by most programs that read DXF files and need not be set by programs that write DXF files)

3             DIMPOST

4             DIMAPOST

5             DIMBLK (obsolete, now object ID)

6             DIMBLK1 (obsolete, now object ID)

7             DIMBLK2 (obsolete, now object ID)

40            DIMSCALE

41            DIMASZ

42            DIMEXO

43            DIMDLI

44            DIMEXE

45            DIMRND

46            DIMDLE

47            DIMTP
<!-- PDF page 49 (printed 41) -->

DIMSTYLE group codes
Group code   Description

48           DIMTM

140          DIMTXT

141          DIMCEN

142          DIMTSZ

143          DIMALTF

144          DIMLFAC

145          DIMTVP

146          DIMTFAC

147          DIMGAP

148          DIMALTRND

71           DIMTOL

72           DIMLIM

73           DIMTIH

74           DIMTOH

75           DIMSE1

76           DIMSE2

77           DIMTAD

78           DIMZIN

79           DIMAZIN

170          DIMALT
<!-- PDF page 50 (printed 42) -->

DIMSTYLE group codes
Group code   Description

171          DIMALTD

172          DIMTOFL

173          DIMSAH

174          DIMTIX

175          DIMSOXD

176          DIMCLRD

177          DIMCLRE

178          DIMCLRT

179          DIMADEC

270          DIMUNIT (obsolete, now use DIMLUNIT AND DIMFRAC)

271          DIMDEC

272          DIMTDEC

273          DIMALTU

274          DIMALTTD

275          DIMAUNIT

276          DIMFRAC

277          DIMLUNIT

278          DIMDSEP

279          DIMTMOVE

280          DIMJUST
<!-- PDF page 51 (printed 43) -->

DIMSTYLE group codes
Group code    Description

281           DIMSD1

282           DIMSD2

283           DIMTOLJ

284           DIMTZIN

285           DIMALTZ

286           DIMALTTZ

287           DIMFIT (obsolete, now use DIMATFIT and DIMTMOVE)

288           DIMUPT

289           DIMATFIT

340           DIMTXSTY (handle of referenced STYLE)

341           DIMLDRBLK (handle of referenced BLOCK)

342           DIMBLK (handle of referenced BLOCK)

343           DIMBLK1 (handle of referenced BLOCK)

344           DIMBLK2 (handle of referenced BLOCK)

371           DIMLWD (lineweight enum value)

372           DIMLWE (lineweight enum value)
