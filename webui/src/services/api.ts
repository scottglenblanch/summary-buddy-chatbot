import axios, { AxiosInstance } from 'axios'
import { ChatResponse, MultiUploadResponse, UploadsListResponse } from '@/types'

// Re-export shared types so components can import them from the api module
export type { ChatResponse, RAGPipelineResponse, MultiUploadResponse, UploadsListResponse } from '@/types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000/api'

const api: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

/**
 * Ask the AI Summary Buddy a question via RAG
 * @param question - The question to ask
 * @returns Promise containing answer and sources
 */
export async function askAiSummaryBuddy(question: string): Promise<ChatResponse> {
  try {
    const response = await api.post<ChatResponse>('/ask-ai-summary-buddy', {
      question,
    })
    return response.data
  } catch (error) {
    throw new Error(
      error instanceof Error
        ? error.message
        : 'Failed to ask AI Summary Buddy'
    )
  }
}

/**
 * Upload one or more documents (.pdf or .txt) to ingest into the knowledge base.
 * The backend converts each to text file(s), stores them, updates the vector
 * database, and runs the RAG embedding step.
 * @param files - The PDF or TXT files to upload
 * @returns Promise containing the aggregate processing result
 */
export async function uploadDocuments(files: File[]): Promise<MultiUploadResponse> {
  try {
    const formData = new FormData()
    files.forEach((file) => formData.append('files', file))
    const response = await api.post<MultiUploadResponse>(
      '/admin/upload-document',
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    )
    return response.data
  } catch (error) {
    const backendMessage =
      axios.isAxiosError(error) &&
      (error.response?.data?.message || error.response?.data?.error)
    throw new Error(
      backendMessage ||
        (error instanceof Error ? error.message : 'Failed to upload documents')
    )
  }
}

/**
 * Crawl a documentation site URL (same-domain, up to 50 pages) and ingest
 * each discovered HTML page into the knowledge base.
 * @param url - Root documentation URL
 * @param maxPages - Maximum number of pages to crawl (capped at 50 by backend)
 */
export async function crawlDocumentationUrl(
  url: string,
  maxPages: number = 50
): Promise<MultiUploadResponse> {
  try {
    const response = await api.post<MultiUploadResponse>('/admin/crawl-documentation', {
      url,
      max_pages: maxPages,
    })
    return response.data
  } catch (error) {
    const backendMessage =
      axios.isAxiosError(error) &&
      (error.response?.data?.message || error.response?.data?.error)
    throw new Error(
      backendMessage ||
        (error instanceof Error
          ? error.message
          : 'Failed to crawl documentation URL')
    )
  }
}

/**
 * Get the current status of the RAG pipeline
 * @returns Promise containing pipeline status
 */
export async function getPipelineStatus(): Promise<any> {
  try {
    const response = await api.get('/admin/pipeline-status')
    return response.data
  } catch (error) {
    throw new Error(
      error instanceof Error
        ? error.message
        : 'Failed to get pipeline status'
    )
  }
}

/**
 * List the original uploaded documents currently stored in the knowledge base.
 * @returns Promise containing the list of stored upload filenames
 */
export async function listUploads(): Promise<UploadsListResponse> {
  try {
    const response = await api.get<UploadsListResponse>('/admin/uploads')
    return response.data
  } catch (error) {
    throw new Error(
      error instanceof Error
        ? error.message
        : 'Failed to list uploaded documents'
    )
  }
}

/**
 * Download a previously uploaded document by filename.
 * @param filename - The name of the stored upload to download
 * @returns Promise that triggers the browser download
 */
export async function downloadUpload(filename: string): Promise<void> {
  try {
    const response = await api.get('/admin/download-pdf', {
      params: { filename },
      responseType: 'blob',
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', filename)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  } catch (error) {
    throw new Error(
      error instanceof Error
        ? error.message
        : `Failed to download ${filename}`
    )
  }
}

/**
 * Download a stored PDF document
 * @returns Promise that triggers download
 */
export async function downloadPDF(): Promise<void> {
  try {
    const response = await api.get('/admin/download-pdf', {
      responseType: 'blob',
    })
    const url = window.URL.createObjectURL(new Blob([response.data]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', 'document.pdf')
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
  } catch (error) {
    throw new Error(
      error instanceof Error
        ? error.message
        : 'Failed to download PDF'
    )
  }
}

export default api
