import SwiftUI
import UniformTypeIdentifiers

struct ContentView: View {
    @StateObject private var api = APIClient()
    @State private var documents: [DocumentItem] = []
    @State private var question = ""
    @State private var answer: ChatResponse?
    @State private var showingImporter = false
    @State private var showingScanner = false
    @State private var isBusy = false
    @State private var errorMessage: String?

    var body: some View {
        NavigationStack {
            List {
                Section {
                    Label {
                        VStack(alignment: .leading, spacing: 4) {
                            Text("Your documents, understood.").font(.headline)
                            Text("Scan, upload and ask questions.").font(.caption).foregroundStyle(.secondary)
                        }
                    } icon: {
                        Image(systemName: "doc.text.viewfinder").font(.system(size: 30)).foregroundStyle(.blue)
                    }
                    .padding(.vertical, 8)
                }
                Section("Add documents") {
                    Button { showingScanner = true } label: { Label("Scan with camera", systemImage: "doc.viewfinder") }
                    Button { showingImporter = true } label: { Label("Import PDF", systemImage: "folder") }
                }
                Section("Library") {
                    if documents.isEmpty {
                        ContentUnavailableView("No documents yet", systemImage: "doc", description: Text("Scan a paper document or import a PDF."))
                    } else {
                        ForEach(documents) { item in Label(item.filename, systemImage: "doc.richtext").lineLimit(1) }
                    }
                }
                Section("Ask your documents") {
                    TextField("What are the key dates?", text: $question, axis: .vertical).lineLimit(2...4)
                    Button { Task { await askQuestion() } } label: {
                        if isBusy { ProgressView() } else { Label("Ask AI", systemImage: "sparkles") }
                    }.disabled(question.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty || isBusy || documents.isEmpty)
                    if let answer {
                        Text(answer.answer).textSelection(.enabled)
                        ForEach(answer.sources) { source in
                            VStack(alignment: .leading, spacing: 3) {
                                Text("\\(source.filename) · Page \\(source.page_number)").font(.caption.bold())
                                Text(source.excerpt).font(.caption).foregroundStyle(.secondary)
                            }
                        }
                    }
                }
            }
            .navigationTitle("DocuMind AI")
            .toolbar {
                ToolbarItem(placement: .topBarTrailing) {
                    Button { Task { await loadDocuments() } } label: { Image(systemName: "arrow.clockwise") }
                }
            }
            .fileImporter(isPresented: $showingImporter, allowedContentTypes: [.pdf]) { result in
                switch result {
                case .success(let url): Task { await upload(url) }
                case .failure(let error): errorMessage = error.localizedDescription
                }
            }
            .sheet(isPresented: $showingScanner) {
                DocumentScanner { url in Task { await upload(url) } }
            }
            .alert("DocuMind AI", isPresented: Binding(get: { errorMessage != nil }, set: { if !$0 { errorMessage = nil } })) {
                Button("OK", role: .cancel) { errorMessage = nil }
            } message: { Text(errorMessage ?? "") }
            .task { await loadDocuments() }
        }
    }

    private func loadDocuments() async {
        do { documents = try await api.fetchDocuments() }
        catch { errorMessage = error.localizedDescription }
    }

    private func upload(_ url: URL) async {
        isBusy = true
        defer { isBusy = false }
        let access = url.startAccessingSecurityScopedResource()
        defer { if access { url.stopAccessingSecurityScopedResource() } }
        do { _ = try await api.uploadPDF(at: url); await loadDocuments() }
        catch { errorMessage = error.localizedDescription }
    }

    private func askQuestion() async {
        isBusy = true
        defer { isBusy = false }
        do { answer = try await api.ask(question, documentIDs: documents.map(\.id)) }
        catch { errorMessage = error.localizedDescription }
    }
}
