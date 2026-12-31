import Foundation
import CoreGraphics

struct Edition {
    let art: String
    var tone: String? = nil
    var music: Bool { art.hasPrefix("jay_") || art.hasPrefix("v_") }
    var dark: Bool { tone == "dark" }
    var colors: [UInt32] {
        if music {
            if dark { return [0xfff4df,0xffda95,0xfff7e9,0x14283c,0] }
            let theme = art.split(separator:"_").dropFirst().first.map(String.init) ?? ""
            switch theme {
            case "snail","garden","tea","bike","fields","animals","campus","botany":
                return [0x122b27,0x0c483d,0x19332a,0xfffefa,0]
            case "rice","piano","dandelion","flowers","balloon","maple","letters","family","seasons","euro":
                return [0x321c1b,0x79202b,0x41262a,0xfff6e8,0]
            default: return [0x102235,0x123956,0x202f41,0xfff9ed,0]
            }
        }
        switch art {
        case "reading","lab": return [0x162B39,0x153C57,0x374334,0xFFF1D0,0xF5EAD0]
        case "school","visit": return [0x342319,0x9D3022,0x604231,0xFFF2D6,0xF5E7CB]
        case "council": return [0x242B22,0x205243,0x543929,0xFFF1D8,0xF7EAD8]
        case "repair": return [0x271D15,0x9D2315,0x482A19,0xFFECDA,0xF6E7C8]
        case "jinggang","xiang","summit": return [0x1C2D28,0x175044,0x504030,0xFFEDD2,0xFAF1DD]
        case "crossing","snowpass","rafts","sail": return [0x1A2735,0x1B405D,0x4B4544,0xFFF2DD,0xF6EFE3]
        case "maps","writing","village": return [0x272121,0x763422,0x513A2C,0xFFEFDC,0xF7E7D4]
        case "training","theodolite","workshop": return [0x242A29,0x203F57,0x4B3E31,0xFDF1D5,0xF6EAD4]
        default: return [0x271F1A,0xA32B1C,0x593C2C,0xFFEFD1,0xF6E7C8]
        }
    }
    var width: CGFloat {
        if music { return 613 }
        switch art {
        case "visit","council","reading","lab","school","repair": return 585
        case "maps","tunnel","workshop","village","oars","jinggang","writing","irrigation": return 505
        case "dawn","loushan","crossing","theodolite","training","xiang","snowpass": return 573
        default: return 690
        }
    }
    var font: String {
        if music { return "STSongti-SC-Black" }
        switch art {
        case "jinggang","xiang","summit","plum","snowpass","maps","village","writing","visit": return "STKaitiSC-Black"
        case "tunnel","repair","loushan","dawn","oars","irrigation","training": return "PingFangSC-Semibold"
        default: return "STSongti-SC-Black"
        }
    }
}

enum Layer { case complete, landscape, excerpt }
