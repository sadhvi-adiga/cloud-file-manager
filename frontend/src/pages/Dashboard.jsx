import { useEffect, useState } from "react";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../api/api";
import Navbar from "../components/Navbar";


function Dashboard() {
  const { token, user } = useAuth();

  const [folders, setFolders] = useState([]);
  const [files, setFiles] = useState([]);

  const [folderName, setFolderName] = useState("");
  const [selectedFolder, setSelectedFolder] = useState("");

  const [selectedFile, setSelectedFile] = useState(null);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");


  async function loadData() {
    setError("");

    try {
      const [folderData, fileData] = await Promise.all([
        apiRequest("/folders/", {}, token),
        apiRequest("/files/", {}, token),
      ]);

      setFolders(folderData);
      setFiles(fileData);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  }


  useEffect(() => {
    loadData();
  }, [token]);


  async function createFolder(event) {
    event.preventDefault();

    setError("");
    setMessage("");

    try {
      await apiRequest(
        "/folders/",
        {
          method: "POST",
          body: JSON.stringify({
            name: folderName,
            parent_id: selectedFolder
              ? Number(selectedFolder)
              : null,
          }),
        },
        token
      );

      setFolderName("");
      setMessage("Folder created successfully.");

      await loadData();

    } catch (err) {
      setError(err.message);
    }
  }


  async function uploadFile(event) {
    event.preventDefault();

    if (!selectedFile) {
      setError("Please select a file.");
      return;
    }

    setError("");
    setMessage("");

    const formData = new FormData();

    formData.append("uploaded_file", selectedFile);

    const query = selectedFolder
      ? `?folder_id=${selectedFolder}`
      : "";

    try {
      await apiRequest(
        `/files/upload${query}`,
        {
          method: "POST",
          body: formData,
        },
        token
      );

      setSelectedFile(null);
      event.target.reset();

      setMessage("File uploaded successfully.");

      await loadData();

    } catch (err) {
      setError(err.message);
    }
  }


  async function downloadFile(file) {
    setError("");

    try {
      const response = await fetch(
        `${import.meta.env.VITE_API_BASE_URL}/files/${file.id}/download`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.detail || "Download failed");
      }

      const blob = await response.blob();

      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = file.name;

      document.body.appendChild(link);
      link.click();
      link.remove();

      URL.revokeObjectURL(url);

    } catch (err) {
      setError(err.message);
    }
  }


  async function deleteFile(fileId) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this file?"
    );

    if (!confirmed) return;

    setError("");
    setMessage("");

    try {
      await apiRequest(
        `/files/${fileId}`,
        { method: "DELETE" },
        token
      );

      setMessage("File deleted successfully.");

      await loadData();

    } catch (err) {
      setError(err.message);
    }
  }


  const visibleFiles = selectedFolder
    ? files.filter(
        (file) => file.folder_id === Number(selectedFolder)
      )
    : files.filter((file) => file.folder_id === null);


  if (loading) {
    return <p className="page-message">Loading dashboard...</p>;
  }


  return (
    <>
      <Navbar />

      <main className="dashboard">
        <header className="dashboard-header">
          <div>
            <h1>My Files</h1>
            <p>Welcome, {user?.full_name || user?.email}</p>
          </div>
        </header>

        {error && <p className="error">{error}</p>}
        {message && <p className="success">{message}</p>}

        <section className="dashboard-grid">

          <div className="panel">
            <h2>Create Folder</h2>

            <form onSubmit={createFolder}>
              <input
                type="text"
                placeholder="Folder name"
                value={folderName}
                onChange={(event) =>
                  setFolderName(event.target.value)
                }
                required
              />

              <label>Parent folder</label>

              <select
                value={selectedFolder}
                onChange={(event) =>
                  setSelectedFolder(event.target.value)
                }
              >
                <option value="">Root folder</option>

                {folders.map((folder) => (
                  <option key={folder.id} value={folder.id}>
                    {folder.name}
                  </option>
                ))}
              </select>

              <button type="submit">Create Folder</button>
            </form>
          </div>


          <div className="panel">
            <h2>Upload File</h2>

            <form onSubmit={uploadFile}>
              <input
                type="file"
                onChange={(event) =>
                  setSelectedFile(event.target.files[0])
                }
                required
              />

              <p className="helper-text">
                Maximum upload size: 10 MB
              </p>

              <button type="submit">Upload File</button>
            </form>
          </div>

        </section>


        <section className="panel">
          <h2>Folders</h2>

          <div className="folder-list">
            {folders.length === 0 ? (
              <p>No folders created yet.</p>
            ) : (
              folders.map((folder) => (
                <button
                  key={folder.id}
                  className={
                    Number(selectedFolder) === folder.id
                      ? "folder-item selected"
                      : "folder-item"
                  }
                  onClick={() =>
                    setSelectedFolder(String(folder.id))
                  }
                >
                  {folder.name}
                </button>
              ))
            )}
          </div>

          <button
            className="secondary-button"
            onClick={() => setSelectedFolder("")}
          >
            View Root Files
          </button>
        </section>


        <section className="panel">
          <h2>
            {selectedFolder
              ? "Selected Folder Files"
              : "Root Files"}
          </h2>

          {visibleFiles.length === 0 ? (
            <p>No files found in this location.</p>
          ) : (
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Type</th>
                    <th>Size</th>
                    <th>Actions</th>
                  </tr>
                </thead>

                <tbody>
                  {visibleFiles.map((file) => (
                    <tr key={file.id}>
                      <td>{file.name}</td>
                      <td>{file.content_type || "Unknown"}</td>
                      <td>
                        {(file.size_bytes / 1024).toFixed(2)} KB
                      </td>
                      <td>
                        <button
                          onClick={() => downloadFile(file)}
                        >
                          Download
                        </button>

                        <button
                          className="danger-button"
                          onClick={() => deleteFile(file.id)}
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

      </main>
    </>
  );
}

export default Dashboard;