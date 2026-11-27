import Foundation
import Combine

enum APIError: LocalizedError {
    case invalidResponse
    case server(String)
    var errorDescription: String? {
        switch self {
        case .invalidResponse: return "Invalid server response."
        case .server(let message): return message
        }
    }
}

@MainActor
final class APIClient: ObservableObject {
    // Simulator: http://127.0.0.1:8000; physical device: use your Mac LAN IP.
    private let baseURL = URL(string: "http://127.0.0.1:8000")!

    func fetchDocuments() async throws -> [DocumentItem] {
        let (data, response) = try await URLSession.shared.data(from: baseURL.appending(path: "documents"))
        try validate(response, data: data)
        return try JSONDecoder().decode([DocumentItem].self, from: data)
    }

    func uploadPDF(at url: URL) async throws -> DocumentItem {
        let data = try Data(contentsOf: url)
        let boundary = UUID().uuidString
        var request = URLRequest(url: baseURL.appending(path: "documents/upload"))
        request.httpMethod = "POST"
        request.setValue("multipart/form-data; boundary=\\(boundary)", forHTTPHeaderField: "Content-Type")
        var body = Data()
        body.append("--\\(boundary)\\r\\n".data(using: .utf8)!)
        body.append("Content-Disposition: form-data; name=\\"file\\"; filename=\\"\\(url.lastPathComponent)\\"\\r\\n".data(using: .utf8)!)
        body.append("Content-Type: application/pdf\\r\\n\\r\\n".data(using: .utf8)!)
        body.append(data)
        body.append("\\r\\n--\\(boundary)--\\r\\n".data(using: .utf8)!)
        request.httpBody = body
        let (responseData, response) = try await URLSession.shared.data(for: request)
        try validate(response, data: responseData)
        return try JSONDecoder().decode(DocumentItem.self, from: responseData)
    }

    func ask(_ question: String, documentIDs: [String]) async throws -> ChatResponse {
        var request = URLRequest(url: baseURL.appending(path: "chat"))
        request.httpMethod = "POST"
        request.setValue("application/json", forHTTPHeaderField: "Content-Type")
        request.httpBody = try JSONEncoder().encode(ChatRequest(question: question, document_ids: documentIDs.isEmpty ? nil : documentIDs))
        let (data, response) = try await URLSession.shared.data(for: request)
        try validate(response, data: data)
        return try JSONDecoder().decode(ChatResponse.self, from: data)
    }

    private func validate(_ response: URLResponse, data: Data) throws {
        guard let http = response as? HTTPURLResponse else { throw APIError.invalidResponse }
        guard (200..<300).contains(http.statusCode) else {
            let detail = (try? JSONSerialization.jsonObject(with: data) as? [String: Any])?["detail"] as? String ?? "Request failed (\\(http.statusCode))."
            throw APIError.server(detail)
        }
    }
}
