import { AiConnect } from '@tensorpass/aiconnect'
import { AiConnectProvider, useAiConnect } from '@tensorpass/aiconnect-react'
import Chat from './chat/Chat'

// The site key is public. When it is empty the SDK simply offers no free answers.
const client = new AiConnect({ siteKey: import.meta.env.VITE_TENSORPASS_SITE_KEY })

// Shows which account the site is connected to, from the connection state.
function AccountStatus() {
  const { state } = useAiConnect()
  if (state.status === 'connected') {
    return <span>Account: {state.providerName}</span>
  }
  // `ended` means the free answers are used up, so don't advertise them then.
  if (state.status === 'noWallet' && state.free && !state.free.ended) {
    return <span>Free answers</span>
  }
  return <span>Not connected</span>
}

export default function App() {
  return (
    <AiConnectProvider client={client}>
      <AccountStatus />
      <Chat />
    </AiConnectProvider>
  )
}
