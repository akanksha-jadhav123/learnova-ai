
import { useState, useRef, useEffect } from "react";
import { uploadPDF, askAgent } from "./services/api";
import AuthScreen from "./components/AuthScreen";

interface Message {
  role: "user" | "assistant";
  text: string;
  citations?: { filename: string; page: number }[];
}

function App() {
  const [token, setToken] = useState<string | null>(
    localStorage.getItem("token")
  );

  const [file, setFile] = useState<File | null>(null);
  const [docId, setDocId] = useState<string | null>(null);
  const [uploadStatus, setUploadStatus] = useState<string>("");
  const [query, setQuery] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // LOGIN
  const handleLogin = (newToken: string) => {
    setToken(newToken);
    localStorage.setItem("token", newToken);
  };

  // LOGOUT
  const handleLogout = () => {
    setToken(null);
    localStorage.removeItem("token");
    setDocId(null);
    setFile(null);
    setMessages([]);
    setUploadStatus("");
  };

  // PDF UPLOAD
  const handleUpload = async () => {
    if (!file || !token) return;

    setUploadStatus("Uploading and processing...");

    try {
      const data = await uploadPDF(file, token);

      setDocId(data.document_id);

      setUploadStatus(
        `✅ Uploaded: ${data.filename} (${data.pages_extracted} pages)`
      );
    } catch (error: unknown) {
      const message =
        error instanceof Error ? error.message : "Something went wrong";

      if (
        message.includes("401") ||
        message.toLowerCase().includes("credentials")
      ) {
        handleLogout();
      } else {
        setUploadStatus(`❌ Error: ${message}`);
      }
    }
  };

  // SEND MESSAGE TO AI AGENT
  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!query.trim() || !token) return;

    const userMessage = query;

    setQuery("");

    setMessages((prev) => [
      ...prev,
      { role: "user", text: userMessage },
    ]);

    setIsLoading(true);

    try {
      // Call the new Agent endpoint
      const data = await askAgent(userMessage, token);

      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: data.answer,
          citations: [], // Agent does not return citations yet
        },
      ]);
    } catch (error: unknown) {
      const message =
        error instanceof Error ? error.message : "Something went wrong";

      if (
        message.includes("401") ||
        message.toLowerCase().includes("credentials")
      ) {
        handleLogout();
      } else {
        setMessages((prev) => [
          ...prev,
          {
            role: "assistant",
            text: `Error: ${message}`,
          },
        ]);
      }
    } finally {
      setIsLoading(false);
    }
  };

  // SHOW LOGIN SCREEN IF USER IS NOT AUTHENTICATED
  if (!token) {
    return <AuthScreen onLogin={handleLogin} />;
  }

  // MAIN APPLICATION
  return (
    <div className="flex h-screen bg-slate-900 text-slate-200 font-sans">

      {/* LEFT SIDEBAR */}
      <div className="w-1/3 bg-slate-800 p-6 flex flex-col border-r border-slate-700">

        <div className="flex justify-between items-center mb-6">
          <h1 className="text-2xl font-bold text-white">
            Learnova AI
          </h1>

          <button
            onClick={handleLogout}
            className="text-sm text-red-400 hover:text-red-300"
          >
            Logout
          </button>
        </div>

        {/* PDF UPLOAD SECTION */}
        <div className="bg-slate-700 p-4 rounded-lg mb-6">

          <h2 className="text-lg font-semibold mb-3">
            1. Upload Study Material
          </h2>

          <input
            type="file"
            accept=".pdf"
            onChange={(e) =>
              setFile(e.target.files?.[0] || null)
            }
            className="block w-full text-sm text-slate-400 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-600 file:text-white hover:file:bg-blue-700 mb-4"
          />

          <button
            onClick={handleUpload}
            disabled={
              !file || uploadStatus.includes("Uploading")
            }
            className="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-slate-600 text-white font-bold py-2 px-4 rounded transition-colors"
          >
            Upload PDF
          </button>

          {uploadStatus && (
            <p className="mt-3 text-sm text-slate-300 break-words">
              {uploadStatus}
            </p>
          )}
        </div>

        {/* DOCUMENT STATUS */}
        <div className="mt-auto text-sm text-slate-500">
          <p>
            Status: {docId ? "Document Loaded" : "Waiting for upload"}
          </p>
        </div>
      </div>

      {/* RIGHT SIDE: CHAT INTERFACE */}
      <div className="w-2/3 flex flex-col bg-slate-900">

        {/* CHAT HEADER */}
        <div className="p-4 border-b border-slate-700 bg-slate-800">
          <h2 className="text-lg font-semibold">
            Chat with your Documents
          </h2>
        </div>

        {/* CHAT MESSAGES */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6">

          {messages.length === 0 && (
            <div className="text-center text-slate-500 mt-20">
              <p className="text-xl mb-2">
                No messages yet.
              </p>

              <p>
                Upload a document on the left, then ask a question here.
              </p>
            </div>
          )}

          {messages.map((msg, idx) => (
            <div
              key={idx}
              className={`flex ${
                msg.role === "user"
                  ? "justify-end"
                  : "justify-start"
              }`}
            >
              <div
                className={`max-w-[80%] p-4 rounded-lg ${
                  msg.role === "user"
                    ? "bg-blue-600 text-white rounded-br-none"
                    : "bg-slate-700 text-slate-200 rounded-bl-none"
                }`}
              >
                <p className="whitespace-pre-wrap">
                  {msg.text}
                </p>

                {/* CITATIONS */}
                {msg.citations && msg.citations.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-slate-600">

                    <p className="text-xs text-slate-400 font-semibold mb-1">
                      Sources:
                    </p>

                    <ul className="text-xs space-y-1">
                      {msg.citations.map((cite, i) => (
                        <li
                          key={i}
                          className="text-blue-300 flex items-center gap-1"
                        >
                          <svg
                            className="w-3 h-3"
                            fill="currentColor"
                            viewBox="0 0 20 20"
                          >
                            <path
                              fillRule="evenodd"
                              d="M4 4a2 2 0 012-2h4.586L15.414 6A2 2 0 0116 7.414V16a2 2 0 01-2 2H6a2 2 0 01-2-2V4zm2 6a1 1 0 011-1h6a1 1 0 110 2H7a1 1 0 01-1-1zm1 3a1 1 0 100 2h6a1 1 0 100-2H7z"
                              clipRule="evenodd"
                            />
                          </svg>

                          {cite.filename} (Page {cite.page})
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            </div>
          ))}

          {/* AI LOADING INDICATOR */}
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-slate-700 text-slate-400 p-4 rounded-lg rounded-bl-none animate-pulse">
                AI is thinking...
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* MESSAGE INPUT */}
        <div className="p-4 border-t border-slate-700 bg-slate-800">

          <form
            onSubmit={handleSendMessage}
            className="flex gap-2"
          >
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={
                docId
                  ? "Ask a question about the document..."
                  : "Upload a document first..."
              }
              disabled={!docId || isLoading}
              className="flex-1 bg-slate-900 text-white border border-slate-600 rounded-lg px-4 py-3 focus:outline-none focus:border-blue-500 disabled:opacity-50"
            />

            <button
              type="submit"
              disabled={!docId || !query.trim() || isLoading}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-slate-600 text-white px-6 py-3 rounded-lg font-semibold transition-colors"
            >
              Send
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}

export default App;
