import { defineStore } from "pinia";

export const useLiveChatStore = defineStore("live-chat", () => {
	const queryCache = useQueryCache();

	// all the stored messages
	const messages = ref(new Map<number, ChatMessage>());

	// all the stored chats
	const chatIds = computed<Set<string>>(
		() => new Set([...unref(messages).values()].map((msg) => msg.chat_id)),
	);

	// add the given message to the collection of messages
	function addMessage(message: ChatMessage) {
		unref(messages).set(message.id, message);

		switch (message.message_type) {
			case ChatMessageType.loan_request_created:
			case ChatMessageType.loan_request_accepted:
			case ChatMessageType.loan_request_cancelled:
			case ChatMessageType.loan_request_accepted:
			case ChatMessageType.loan_request_rejected:
			case ChatMessageType.loan_started:
			case ChatMessageType.loan_ended:
				queryCache.invalidateQueries({ key: ["me", "loans"] });
				queryCache.invalidateQueries({ key: ["me", "borrowings"] });
			case ChatMessageType.item_not_available:
			case ChatMessageType.item_available:
				queryCache.invalidateQueries({ key: ["item", message.item_id] });
				queryCache.invalidateQueries({ key: ["me", "items", message.item_id] });
				break;
		}
	}

	// get all stored messages from the given chat ID
	function getChatMessages(
		chatId: MaybeRefOrGetter<string>,
	): Ref<Array<ChatMessage>> {
		return computed(() => _getChatMessages(toValue(chatId)));
	}
	function _getChatMessages(chatId: string): Array<ChatMessage> {
		return [...unref(messages).values()].filter(
			(msg) => msg.chat_id === chatId,
		);
	}

	// get last message in chat
	function _getChatLastMessage(chatId: string): ChatMessage | undefined {
		return _getChatMessages(chatId).sort((a, b) => b.id - a.id)[0];
	}

	const savedChats = ref(new Map<string, Chat>());

	async function ensureChat(chatId: string) {
		if (unref(savedChats).get(chatId)) return;

		unref(savedChats).set(
			chatId,
			await $api("/v1/me/chats/{chat_id}", {
				path: {
					chat_id: chatId,
				},
			}),
		);
	}

	// trigger chat loading as a side effect, not inside computed
	watchEffect(() => {
		for (const chatId of unref(chatIds)) ensureChat(chatId);
	});

	const chats = computed<Array<Chat>>(() => {
		return [...unref(savedChats).values()].map((chat) => ({
			...chat,
			last_message_id: _getChatLastMessage(chat.id)?.id ?? 0,
		}));
	});

	const { $api } = useNuxtApp();

	async function prefetchMessages() {
		const chats = await $api("/v1/me/chats");

		await Promise.all(
			chats.map((chat) =>
				$api("/v1/me/chats/{chat_id}/messages", {
					path: { chat_id: chat.id },
				}).then((messages) => messages.map(addMessage)),
			),
		);
	}

	const { loggedIn } = useAuth();
	watch(loggedIn, (_loggedIn) => {
		if (_loggedIn === true) prefetchMessages();
	});

	function reset() {
		unref(messages).clear();
		unref(savedChats).clear();
	}

	return {
		messages: computed(() => [...unref(messages).values()]),
		chats,
		chatIds,
		addMessage,
		getChatMessages,
		reset,
	};
});
