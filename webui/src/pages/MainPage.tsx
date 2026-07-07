import Chat from '@/components/Chat'
import UploaderPanel from '@components/UploaderPanel'
import '../styles/SummaryBuddyPage.css'

export default function MainPage() {
  return (
    <div className="page-container">
      <header className="page-header">
        <div className="header-content">
          <h1>🌍 Summary Buddy</h1>
        </div>
      </header>

      <main className="page-content">
        <div className="page-split">
          <section className="page-split-pane chat-pane">
            <Chat />
          </section>
          <section className="page-split-pane admin-pane">
            <UploaderPanel />
          </section>
        </div>
      </main>

      <footer className="page-footer">
        <p>&copy; 2025 Summary Buddy Chatbot. All rights reserved.</p>
      </footer>
    </div>
  )
}
