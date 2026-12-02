<script setup lang="ts">
import { Menu, MessageSquare, Package, ShieldAlert } from "lucide-vue-next";

definePageMeta({
	layout: "chats",
});

// get chat ID from route
const route = useRoute();
const chatId = computed<string | undefined>(() => {
	const _chatId = String(route.params.chat_id);
	return verifyChatIdFormat(_chatId) ? _chatId : undefined;
});
useAuth({ fallbackRoute: "/chats" });

const { me } = useMe();

// chat data for dropdown menu
const { chat } = useChat(computed(() => unref(chatId) ?? ""));

const { narrowWindow } = useNarrowWindow();
const drawerMode = computed<boolean>(() => unref(narrowWindow));

// chats drawer open state
const chatsDrawerOpen = ref(false);

// report
const reportDialogOpen = ref(false);
const { mutateAsync: reportChat } = useReportChatMutation(
	computed(() => unref(chatId) ?? ""),
);
</script>

<template>
  <AppPage logged-in-only>
    <!-- Header bar (mobile only) -->
    <template
      v-if="chatId == null"
      #mobile-header-bar
    >
      <h1>Chats</h1>
    </template>
    <template
      v-else
      #mobile-header-bar
    >
      <AppBack />
      <h1>{{ chat?.item.name ?? 'Chat' }}</h1>

      <DropdownMenu v-if="chat">
        <DropdownItem
          :icon="Package"
          :target="`/explore/item/${chat.item.id}`"
        >
          Voir l'objet
        </DropdownItem>
        <DropdownItem
          :icon="ShieldAlert"
          red
          @click="reportDialogOpen = true"
        >
          Signaler
        </DropdownItem>
      </DropdownMenu>
    </template>

    <!-- Chats (desktop version) -->
    <template #desktop>
      <main class="desktop">
        <ChatView
          v-if="chatId && me"
          :chat-id="chatId"
          :me="me"
        >

          <template #menu>
            <DropdownMenu v-if="chat">
              <DropdownItem
                :icon="Package"
                :target="`/explore/item/${chat.item.id}`"
              >
                Voir l'objet
              </DropdownItem>
              <DropdownItem
                :icon="ShieldAlert"
                red
                @click="reportDialogOpen = true"
              >
                Signaler
              </DropdownItem>
            </DropdownMenu>
          </template>

        </ChatView>
        
        <FloatingToggle
          v-model="chatsDrawerOpen"
        >
          <Menu
            :size="24"
            :stroke-width="1.33"
          />
        </FloatingToggle>
        <ConditionalDrawerOverlay
          :model-value="chatsDrawerOpen || chatId == null"
          position="left"
          :page="false"
          :drawer="drawerMode"
          @update:model-value="v => chatId != null && (chatsDrawerOpen = (v == true))"
        >
          <ChatsList :active="chatId" />
        </ConditionalDrawerOverlay>
      </main>
    </template>

    <!-- Chats (mobile version) -->
    <template #mobile>
      <main
        v-if="chatId == null"
      >
        <ChatsList />
      </main>
      <main
        v-else
        class="mobile"
      >
        <ChatView
          v-if="chatId && me"
          :chat-id="chatId"
          :me="me"
        />
      </main>
    </template>

    <!-- Report dialog (mobile) -->
    <ReportDialog
      v-if="chatId"
      v-model="reportDialogOpen"
      :submit="reportChat"
      :context="{ chat_id: chatId }"
    />
  </AppPage>
</template>

<style scoped lang="scss">
.AppPage {
  @include flex-column;
  flex: 1;
  min-height: 0;
  align-items: stretch;
}

main.mobile {
  height: 100%;

  .ChatView {
    height: 100%;
  }
}

main.desktop {
  display: flex;
  flex-direction: row-reverse !important;
  justify-content: flex-end;
  margin: $space-8;
  flex: 1;
  min-height: 0;
  position: relative;

  background: $bg-surface;
  border-radius: $radius-lg;
  box-shadow: $shadow-md;
  border: 1px solid $divider;
  overflow: hidden;

  .FloatingToggle {
    position: absolute;
    top: 1em;
    left: 1em;
    background: $bg-surface;
    box-shadow: $shadow-md;
  }

  & > .ConditionalDrawerOverlay {
    @include flex-column;
    flex: 1;
    max-width: 500px;
    border-right: 1px solid $neutral-200;
    & > * {
      width: 100%;
    }
  }

  & > .ChatView {
    flex: 1;
  }
}
</style>
