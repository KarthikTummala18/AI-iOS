import Foundation

struct DocumentItem: Codable, Identifiable {
    let id: String
    let filename: String
    let created_at: String
}

struct ChatRequest: Encodable {
    let question: String
    let document_ids: [String]?
}

struct ChatSource: Codable, Identifiable {
    var id: String { "\\(document_id)-\\(page_number)-\\(filename)" }
    let document_id: String
    let filename: String
    let page_number: Int
    let excerpt: String
}

struct ChatResponse: Codable {
    let answer: String
    let sources: [ChatSource]
}
