#include<stdio.h>
#include<stdlib.h>
#include<stdbool.h>
#include<string.h>
#include<regex.h>
#include <curl/curl.h>
#include <cjson/cJSON.h>


/*
set -a
source ../.env
set +a
./agent
*/

#define OPENROUTER_BASE_URL getenv("OPENROUTER_BASE_URL")
#define OPENROUTER_API_KEY getenv("OPENROUTER_API_KEY")
#define MODEL getenv("MODEL")

char * read_file(const char* file_path){
    FILE *fp = fopen(file_path,"rb");
    fseek(fp, 0, SEEK_END);   // Move file pointer to the end
    long size = ftell(fp);    // Get current byte position (the file size)
    rewind(fp);               // Optional: reset pointer back to the start
    char * buffer = (char*)malloc((size_t)size + 1);
    size_t bytes_read= fread(buffer,sizeof(char),size,fp);
    buffer[bytes_read]='\0';
    fclose(fp);
    return buffer;
}

/*
ptr	void *	Pointer to the destination buffer (memory block) where the read data will be stored.
size	size_t	Size in bytes of each individual element to be read (e.g., 1 or sizeof(char) for bytes, sizeof(int) for integers).
count	size_t	Number of elements to read, each with a size of size bytes.
stream	FILE *	Pointer to the open FILE object you are reading from.

*/

struct Message{
    const char* role;
    char* content;
    char* name;
    struct Message* next;
};

struct Response{

};

struct Message* createMessageNode(char* role,char* content){
    struct Message* node = (struct Message*)malloc(sizeof(struct Message));
    node->role = role;
    node->content=strdup(content);;
    node->next = NULL;
    return node;
}

bool is_exit_command(const char *inp) {
    char word[16], extra;
    // " %15s" skips leading spaces, " %c" catches any second word
    if (sscanf(inp, " %15s %c", word, &extra) != 1) return false;
    return strcmp(word, "exit") == 0 || strcmp(word, "bye") == 0
        || strcmp(word, "-1") == 0;
}


int main(void) {
    char *system_prompt = read_file("../docs/system_prompt.md");
    if (!system_prompt) return 1;

    struct Message *head = createMessageNode("system", system_prompt);
    struct Message *tail = head;
    free(system_prompt);

    char inp[10000];
    while (printf("User : >>>>  "),fflush(stdout),fgets(inp, sizeof inp, stdin)) {
        if (is_exit_command(inp)) break;
        inp[strcspn(inp, "\n")] = '\0';

        tail->next = createMessageNode("user", inp);
        tail = tail->next;

        // struct Response* response = chat_completion(MODEL,head);

        tail->next = createMessageNode("assistant","response");
        tail = tail->next;
        if(is_exit_command(tail->content)) break;
        printf("Agent : >>>>  %s\n", tail->content);
    }
    return 0;
}

