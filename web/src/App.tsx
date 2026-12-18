import { AiConnect } from '@tensorpass/aiconnect'
import { AiConnectProvider, useAiConnect } from '@tensorpass/aiconnect-react'
import Chat from './chat/Chat'

const client = new AiConnect()

// Shows which account the site is connected to, from the connection state.
function AccountStatus() {
  const { state } = useAiConnect()
  if (state.status === 'connected') {
    return <span>Account: {state.providerName}</span>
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
