// Cut the product out of a real photo with Apple Vision, on a Mac. Free, no network.
//
//   swift cutout.swift <in> <out.png> [--bg RRGGBB] [--mask <mask.png>]
//
// Without --bg the ground is transparent. With --bg the ground is that flat sRGB colour (hex, no #).
// --mask also writes the soft mask (white = kept), to check the edge.
// It changes only the ground. The product's own pixels stay as shot.
// Needs macOS 14 or later (VNGenerateForegroundInstanceMaskRequest) and Swift (Xcode or its command line tools).

import CoreImage
import CoreImage.CIFilterBuiltins
import Foundation
import Vision

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(1)
}

let usage = "usage: swift cutout.swift <in.jpg|png|heic> <out.png> [--bg RRGGBB] [--mask <mask.png>]"
var positional: [String] = []
var bgHex: String?
var maskPath: String?
var rest = Array(CommandLine.arguments.dropFirst())
while !rest.isEmpty {
    let arg = rest.removeFirst()
    switch arg {
    case "--bg":
        guard !rest.isEmpty else { fail(usage) }
        bgHex = rest.removeFirst()
    case "--mask":
        guard !rest.isEmpty else { fail(usage) }
        maskPath = rest.removeFirst()
    case "-h", "--help":
        print(usage)
        exit(0)
    default:
        if arg.hasPrefix("-") { fail("unknown flag \(arg)\n\(usage)") }
        positional.append(arg)
    }
}
guard positional.count == 2 else { fail(usage) }
let inURL = URL(fileURLWithPath: positional[0])
let outURL = URL(fileURLWithPath: positional[1])
guard outURL.pathExtension.lowercased() == "png" else { fail("the output must be a .png file") }
if let m = maskPath, !m.lowercased().hasSuffix(".png") { fail("the mask must be a .png file") }

func parseHex(_ raw: String) -> CIColor {
    let hex = raw.hasPrefix("#") ? String(raw.dropFirst()) : raw
    guard hex.count == 6, let v = UInt32(hex, radix: 16) else { fail("--bg takes a 6 digit hex colour, like 4A1F24") }
    let sRGB = CGColorSpace(name: CGColorSpace.sRGB)!
    return CIColor(red: CGFloat((v >> 16) & 0xFF) / 255, green: CGFloat((v >> 8) & 0xFF) / 255,
                   blue: CGFloat(v & 0xFF) / 255, alpha: 1, colorSpace: sRGB)!
}
let bgColor = bgHex.map(parseHex)

guard var photo = CIImage(contentsOf: inURL, options: [.applyOrientationProperty: true]) else {
    fail("cannot read \(inURL.path)")
}
photo = photo.transformed(by: CGAffineTransform(translationX: -photo.extent.origin.x, y: -photo.extent.origin.y))
let extent = photo.extent

let handler = VNImageRequestHandler(ciImage: photo)
let request = VNGenerateForegroundInstanceMaskRequest()
do { try handler.perform([request]) } catch { fail("Vision failed: \(error.localizedDescription)") }
guard let result = request.results?.first, !result.allInstances.isEmpty else {
    fail("Vision found no foreground object in \(inURL.lastPathComponent)")
}
let maskBuffer: CVPixelBuffer
do {
    maskBuffer = try result.generateScaledMaskForImage(forInstances: result.allInstances, from: handler)
} catch { fail("Vision mask failed: \(error.localizedDescription)") }
var mask = CIImage(cvPixelBuffer: maskBuffer)
if mask.extent.size != extent.size {
    mask = mask.transformed(by: CGAffineTransform(scaleX: extent.width / mask.extent.width,
                                                  y: extent.height / mask.extent.height))
}

let ground = (bgColor.map { CIImage(color: $0) } ?? CIImage(color: .clear)).cropped(to: extent)
let blend = CIFilter.blendWithMask()
blend.inputImage = photo
blend.backgroundImage = ground
blend.maskImage = mask
guard let output = blend.outputImage?.cropped(to: extent) else { fail("compositing failed") }

let context = CIContext()
let sRGB = CGColorSpace(name: CGColorSpace.sRGB)!
do {
    try context.writePNGRepresentation(of: output, to: outURL, format: .RGBA8, colorSpace: sRGB)
    if let m = maskPath {
        try context.writePNGRepresentation(of: mask.cropped(to: extent), to: URL(fileURLWithPath: m),
                                           format: .RGBA8, colorSpace: sRGB)
    }
} catch { fail("cannot write: \(error.localizedDescription)") }
print("cutout: \(result.allInstances.count) object(s), \(Int(extent.width))x\(Int(extent.height)), "
    + "ground \(bgHex ?? "transparent") -> \(outURL.path)")
