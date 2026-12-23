#!/usr/bin/env swift
// Export macOS CoreText Bezier SVG <path> outlines for Chinese/English inline phrases.
// Usage: swift glyph_to_svg_path.swift --out <output.json> [--size 15.0] [--font PingFangSC-Semibold] <phrase1> <phrase2> ...
import CoreGraphics
import CoreText
import Foundation

var args = Array(CommandLine.arguments.dropFirst())
var outPath = ""
var fontSize: CGFloat = 15.0
var fontName = "PingFangSC-Semibold"
var phrases: [String] = []

var idx = 0
while idx < args.count {
    let a = args[idx]
    if a == "--out" && idx + 1 < args.count {
        outPath = args[idx + 1]
        idx += 2
    } else if a == "--size" && idx + 1 < args.count {
        if let v = Double(args[idx + 1]) { fontSize = CGFloat(v) }
        idx += 2
    } else if a == "--font" && idx + 1 < args.count {
        fontName = args[idx + 1]
        idx += 2
    } else if a == "--help" || a == "-h" {
        print("Usage: swift glyph_to_svg_path.swift --out <output.json> [--size 15.0] [--font PingFangSC-Semibold] <phrase1> ...")
        exit(0)
    } else {
        phrases.append(a)
        idx += 1
    }
}

guard !outPath.isEmpty, !phrases.isEmpty else {
    fputs("Error: --out <path> and at least one phrase are required.\n", stderr)
    exit(1)
}

let font = CTFontCreateWithName(fontName as CFString, fontSize, nil)
let svgHeight = Int(ceil(fontSize * 1.53))
let baselineY: CGFloat = fontSize * 1.106

func pathToSVG(_ cgPath: CGPath, dx: CGFloat, baseline: CGFloat) -> String {
    var cmds: [String] = []
    func fmt(_ v: CGFloat) -> String {
        let r = (v * 100).rounded() / 100
        if r == r.rounded() { return String(Int(r)) }
        return String(format: "%.2f", r).replacingOccurrences(of: #"0+$"#, with: "", options: .regularExpression)
    }
    cgPath.applyWithBlock { elemPtr in
        let elem = elemPtr.pointee
        let pts = elem.points
        switch elem.type {
        case .moveToPoint:
            cmds.append("M\(fmt(pts[0].x + dx)) \(fmt(baseline - pts[0].y))")
        case .addLineToPoint:
            cmds.append("L\(fmt(pts[0].x + dx)) \(fmt(baseline - pts[0].y))")
        case .addQuadCurveToPoint:
            cmds.append("Q\(fmt(pts[0].x + dx)) \(fmt(baseline - pts[0].y)) \(fmt(pts[1].x + dx)) \(fmt(baseline - pts[1].y))")
        case .addCurveToPoint:
            cmds.append("C\(fmt(pts[0].x + dx)) \(fmt(baseline - pts[0].y)) \(fmt(pts[1].x + dx)) \(fmt(baseline - pts[1].y)) \(fmt(pts[2].x + dx)) \(fmt(baseline - pts[2].y))")
        case .closeSubpath:
            cmds.append("Z")
        @unknown default:
            break
        }
    }
    return cmds.joined(separator: " ")
}

var result: [String: [String: Any]] = [:]
for phrase in phrases {
    let attr = NSAttributedString(string: phrase, attributes: [kCTFontAttributeName as NSAttributedString.Key: font])
    let line = CTLineCreateWithAttributedString(attr)
    var ascent: CGFloat = 0
    var descent: CGFloat = 0
    var leading: CGFloat = 0
    let textWidth = CGFloat(CTLineGetTypographicBounds(line, &ascent, &descent, &leading))
    let svgWidth = Int(ceil(textWidth)) + 4
    let startX = (CGFloat(svgWidth) - textWidth) / 2.0

    var parts: [String] = []
    let runs = CTLineGetGlyphRuns(line) as NSArray
    for case let run as CTRun in runs {
        let count = CTRunGetGlyphCount(run)
        var glyphs = [CGGlyph](repeating: 0, count: count)
        var positions = [CGPoint](repeating: .zero, count: count)
        CTRunGetGlyphs(run, CFRangeMake(0, count), &glyphs)
        CTRunGetPositions(run, CFRangeMake(0, count), &positions)
        let runAttrs = CTRunGetAttributes(run) as NSDictionary
        let runFont = (runAttrs[kCTFontAttributeName] as! CTFont?) ?? font
        for i in 0..<count {
            if let gPath = CTFontCreatePathForGlyph(runFont, glyphs[i], nil) {
                let d = pathToSVG(gPath, dx: startX + positions[i].x, baseline: baselineY)
                if !d.isEmpty { parts.append(d) }
            }
        }
    }
    result[phrase] = [
        "width": svgWidth,
        "height": svgHeight,
        "d": parts.joined(separator: " "),
    ]
}

let outURL = URL(fileURLWithPath: outPath)
try FileManager.default.createDirectory(at: outURL.deletingLastPathComponent(), withIntermediateDirectories: true)
let jsonData = try JSONSerialization.data(withJSONObject: result, options: [.prettyPrinted, .sortedKeys])
try jsonData.write(to: outURL)
print("Exported \(result.count) CoreText vector glyph paths -> \(outPath) (\(max(1, jsonData.count / 1024)) KB)")
