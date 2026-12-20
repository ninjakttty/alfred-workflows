import AppKit
let image = NSImage(size: NSSize(width: 512, height: 512))
image.lockFocus()
NSColor(calibratedRed: 0.12, green: 0.15, blue: 0.20, alpha: 1).setFill()
NSBezierPath(roundedRect: NSRect(x: 0, y: 0, width: 512, height: 512), xRadius: 105, yRadius: 105).fill()
NSColor(calibratedRed: 1, green: 0.68, blue: 0.18, alpha: 1).setFill()
NSBezierPath(roundedRect: NSRect(x: 126, y: 100, width: 210, height: 255), xRadius: 24, yRadius: 24).fill()
let handle = NSBezierPath(roundedRect: NSRect(x: 293, y: 159, width: 106, height: 145), xRadius: 28, yRadius: 28)
handle.lineWidth = 28
handle.stroke()
NSColor.white.setFill()
NSBezierPath(roundedRect: NSRect(x: 111, y: 320, width: 240, height: 64), xRadius: 30, yRadius: 30).fill()
for x in [166, 226, 286] {
 NSBezierPath(roundedRect: NSRect(x: x, y: 145, width: 12, height: 140), xRadius: 6, yRadius: 6).fill()
}
image.unlockFocus()
let bitmap = NSBitmapImageRep(data: image.tiffRepresentation!)!
try bitmap.representation(using: .png, properties: [:])!.write(to: URL(fileURLWithPath: CommandLine.arguments[1]))
