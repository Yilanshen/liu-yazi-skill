// Local PDFKit reader for macOS. OCR runs only if requested.
import Foundation
import PDFKit
import Vision

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(2)
}
let args = CommandLine.arguments
guard args.count == 5,
      let pdf = PDFDocument(url: URL(fileURLWithPath: args[1])),
      !pdf.isLocked, let first = Int(args[2]), let last = Int(args[3])
else { fail("无法打开文件，请检查 PDF 和访问权限。") }

func emit(_ row: [String: Any]) {
    guard let data = try? JSONSerialization.data(withJSONObject: row) else {
        fail("无法编码页面。")
    }
    FileHandle.standardOutput.write(data)
    FileHandle.standardOutput.write(Data([10]))
}
func recognize(_ page: PDFPage) throws -> String {
    let image = page.thumbnail(of: NSSize(width: 1800, height: 2400), for: .cropBox)
    guard let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else { return "" }
    let request = VNRecognizeTextRequest()
    request.recognitionLanguages = ["zh-Hant", "zh-Hans", "en-US"]
    request.recognitionLevel = .accurate
    request.usesLanguageCorrection = false
    request.minimumTextHeight = 0.003
    try VNImageRequestHandler(cgImage: cg, options: [:]).perform([request])
    return (request.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
}
let end = last == 0 ? pdf.pageCount : last
guard first >= 1 && first <= end && end <= pdf.pageCount else { fail("文件页范围超出实际页数 \(pdf.pageCount)。") }
emit(["total":pdf.pageCount])
for i in first...end {
    autoreleasepool {
        guard let p = pdf.page(at:i-1) else {
            emit(["page":i, "source":"无法读取", "text":""])
            return
        }
        var t = p.string ?? ""
        var how = "文字层"
        if args[4] == "ocr" && t.filter({$0.isLetter}).count < 20 {
            do {
                let o = try recognize(p)
                if o.filter({$0.isLetter}).count > t.filter({$0.isLetter}).count {
                    t = o
                    how = "OCR"
                } else { how = "OCR未改善" }
            } catch { FileHandle.standardError.write(Data("文件页\(i) 识别失败。\(error)\n".utf8))
                how = "OCR失败"
            }
        }
        emit(["page":i,"source":how,"text":t])
    }
}
