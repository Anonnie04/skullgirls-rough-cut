// Included inside Menu, after the rollback state/callback definitions.
enum class OnlineScreen {connection,lobby,browser,assists};
OnlineScreen online_screen=OnlineScreen::connection;
bool online_open=false,online_selecting=false,online_competitive=false,online_cancelled=false;
bool online_loaded=false,online_started=false,online_result_sent=false,online_help=false;
bool online_command_list=false;
bool online_aborted_loading=false;
std::array<std::string,4> online_fields{"127.0.0.1","24517","ROUGH-CUT-ROOM-01","PLAYER"};
skullgirls::NetSecurity online_security=skullgirls::NetSecurity::automatic;
std::size_t online_cursor=4;
std::string online_error,online_compatibility,online_chat_draft;
bool online_chatting=false;
unsigned online_last_side=256,online_held=0,online_controller=0,online_edges=0,online_commands=0;
unsigned online_spectator_frame=0,online_wait=0,online_next_checksum=60;
unsigned online_spectator_budget=120;
std::optional<std::uint32_t> online_epoch;
std::optional<skullgirls::OnlineMatch> online_rules;
skullgirls::OnlineSelection online_local_selection;
// Seat changes republish the last saved team, even if a disconnect
// interrupts the assist editor before the player confirms the new choices.
std::array<unsigned,3> online_assist_draft{};
std::shared_ptr<skullgirls::OnlineLobby> online_lobby;
std::shared_ptr<skullgirls::OriginalNetplayProtocol> online_protocol;
std::unique_ptr<skullgirls::NetplaySession> online_session;
struct OnlineConnection {std::shared_ptr<skullgirls::TcpNetplayTransport> transport;std::string compatibility;};
std::future<OnlineConnection> online_connection;

bool competitive_match()const{return local_versus||online_competitive||arcade.has_value()||story_fight();}
static std::wstring online_wide(const std::string& s){return std::wstring(s.begin(),s.end());}

static void hash_online_fighter(skullgirls::LogicalNetHash& h,const PracticeFighter& f){
    h.fields(f.practice_x,f.palette_slot,f.attack_instance,f.last_head_hit_instance,f.practice_left,f.practice_right,f.practice_down,f.practice_up,
        f.dash_direction,f.dash_facing_right,f.forward_dash,f.dash_frame,f.dash_tick,f.movement_sprite,f.walk_tick,f.dash_velocity,f.idle_tick,
        f.walk_direction,f.ground_transition,f.ground_transition_tick,f.ground_facing,f.stance_tick,f.crouching,f.rising,
        f.jump_start,f.air_ticks,f.landing,f.landing_lockout,f.attack_landing,f.jump_height,f.jump_velocity,f.jump_horizontal,f.jump_direction,f.jump_facing_right,
        f.air_dash_used,f.super_jump,f.dash_jump,f.air_dash_tick,f.air_dash_lockout,f.fall_tick,f.air_dash_fall,f.air_hurt_fall,
        f.air_dash_direction,f.pending_air_dash,f.normal_input,f.active_normal,f.pressed_punches,f.pressed_kicks,
        f.held_attack_buttons,f.script_inputs,f.script_held_buttons,f.next_script_record,f.script_move_age,
        f.hairball_speed,f.airball_lift,f.hairball_roll_ticks,f.updo_flight_ticks,f.airball_dash_cancelled,f.airball_used,
        f.airball_hits,f.airball_blocks,f.taunt_step,f.taunt_ticks,f.blockbuster_ticks,f.fenrir_connected,f.fenrir_captured,
        f.ringlet_strength,f.ringlet_entry_ticks,f.tension,f.meter_remainder,f.queued_followup,f.queued_jump,f.normal_frame,f.normal_tick,f.normal_pose,
        f.normal_contact,f.normal_hit_landed,f.trailing_threat,f.published_support,f.guard_phase,f.guard_stance,f.guard_special_height,f.guard_tick,
        f.recoil_source_slot,f.recoil_same_team,f.pushblock_stun,f.pushblock_pending,
        f.burst_available,f.burst_ticks,f.burst_fall_tick,f.burst_connected,
        f.throw_phase,f.throw_source,f.throw_tick,f.throw_input,f.aerial_throw,f.forward_ground_throw,f.throw_facing_right,
        f.hurt_group,f.scaling_hits,f.armor_before_hit,f.hit_stop,f.blockstun,f.hurt_hold,f.heavy_reaction,f.reaction_code,f.recoil_x,f.recoil_ticks,
        f.reaction_phase,f.hurt_height,f.hurt_facing_right,f.hurt_phase,f.hurt_frame,f.hurt_tick,f.dash_input_history);
    for(const auto& input:f.normal_inputs)h.fields(input.buttons,input.down);
    h.script(f.script_state);h.visual(f.visual);
    h.add(bool(f.buffered_special));if(f.buffered_special)h.fields(f.buffered_special->command.move,f.buffered_special->command.strength,
        f.buffered_special->command.half_circle,f.buffered_special->ticks,f.buffered_special->facing_right);
    const auto* actor=f.scripted();h.add(bool(actor));
    if(f.valentine)h.add(f.valentine->record_overrun);
    if(actor)h.fields(bool(actor->frozen_command),actor->frozen_command.value_or(0));
    if(actor){h.fields(actor->move,actor->record,actor->ticks,actor->age,actor->pose,actor->held,actor->facing_right,
        actor->hit_resolved,actor->marker_threat,actor->reacting,actor->captured_target,actor->release_target,actor->capture_attached,
        actor->throw_damage,actor->record_duration,actor->record_protection,actor->contact_height,actor->meter_remainder,actor->script_random_state,actor->uses_script_random,actor->inputs);
        h.script(actor->state);h.script(actor->target_state);h.visual(actor->visual);
        h.add(bool(actor->movement));if(actor->movement)h.effect(*actor->movement);
    }
    if(f.double_actor)h.fields(f.double_actor->rush_focus,f.double_actor->rush_opponent_x);
    h.add(bool(f.blockbuster_playback));if(f.blockbuster_playback)h.effect(*f.blockbuster_playback);
    h.add(bool(f.special_playback));if(f.special_playback)h.effect(*f.special_playback);
    h.add(bool(f.throw_playback));if(f.throw_playback)h.effect(*f.throw_playback);
    h.add(bool(f.sequel_entry));if(f.sequel_entry)h.effect(*f.sequel_entry);
    h.fields(f.wall_bounce_tick,f.recoil_landed,f.waking_up,f.ground_tech_direction);
    h.add(bool(f.reaction_playback));if(f.reaction_playback)h.effect(*f.reaction_playback);
    const bool robo_reaction=f.robofortune && f.robofortune->reaction;
    h.add(robo_reaction);if(robo_reaction)h.effect(*f.robofortune->reaction);
    h.add(f.regular_tag_entry);
    h.add(f.ringlet_spikes.size());
    for(const auto& p:f.ringlet_spikes)
        h.fields(p.x,p.facing_right,p.attack_instance,p.palette_slot,p.frame,p.tick,p.hit,p.spin,
                 p.clashes.id,p.clashes.targets,p.clashes.stop);
    h.add(bool(f.tricobezoar));
    if(f.tricobezoar) {
        const auto& p=*f.tricobezoar;
        h.fields(p.x,p.y,p.facing_right,p.attack_instance,p.palette_slot,p.age,p.outside,p.connected,
                 p.clashes.id,p.clashes.targets,p.clashes.stop);
    }
}
static std::uint32_t online_state_checksum(const NetplayState& state){
    skullgirls::LogicalNetHash h;const auto& s=state.simulation;
    h.fields(s.stage_tick,s.camera_center,s.camera_bottom,s.boundary_center,s.camera_zoom,
        s.training_rng,s.recent_dummy_contact,state.held,state.previous,state.edges,state.commands,state.simulation_frame,state.end_frame,state.next_entity,state.paused,
        s.presentation.phase,s.presentation.buttons_locked,s.presentation.tick,s.presentation.defeated,s.intro_cycle,s.win_cycle,
        s.versus.remaining_ticks,s.versus.timeout,s.versus.round_awarded,s.versus.match_over,s.versus.wins);
    std::ostringstream rng;rng<<s.cpu_rng;h.add(rng.str());
    const auto travel=[&](const PracticeTeamTravel& t){h.fields(t.x,t.height,t.facing_right,t.motion,t.ticks,t.span,t.pose,t.landing_ticks,
        t.exit_flight_ticks,t.takeoff_height,t.progress,t.exit_gate);};
    for(unsigned side=0;side<2;++side){
        const auto& box=s.push_boxes[side];
        h.add(bool(box));if(box)h.fields(box->x,box->y,box->edges);
        hash_online_fighter(h,s.fighters[side]);const auto& team=s.teams[side];const auto& stats=s.stats[side];
        h.fields(team.active_slot,team.assist_cooldown,team.assist_combo_lock,stats.life,stats.life_remainder,stats.recoverable_life,stats.last_hit,stats.damage,stats.maximum,
            stats.hits,stats.blocked_hits,stats.total_hits,stats.total_blocks,stats.combo,stats.combo_attacks,
            s.inputs[side].entries,s.inputs[side].count,s.inputs[side].last);
        for(const auto& health:team.health)h.fields(health.life,health.life_remainder,health.recoverable_life);
        for (const auto flags : team.reserve_commands) h.add(flags);
        h.add(team.dahlia_ammunition);
        h.add(team.valentine_vials);
        h.add(team.squigly_charges);
        h.add(team.beowulf_hype);
        for(const auto& owner:team.effect_owners) {
            h.add(bool(owner));
            if(owner)h.script(*owner);
        }
        h.add(bool(team.assist));if(team.assist){hash_online_fighter(h,team.assist->fighter);h.fields(team.assist->phase,team.assist->actor.slot,
            team.assist->command.move,team.assist->command.strength,team.assist->command.half_circle,
            team.assist->command.assist_source);
            const auto& strike=team.assist->point_contact;
            h.fields(strike.instance,strike.slot,bool(strike.descriptor));
            if(strike.descriptor)h.fields(strike.descriptor->damage,strike.descriptor->height,
                strike.descriptor->stun,strike.descriptor->stop,strike.descriptor->strength);
            travel(team.assist->actor.travel);}
        h.add(bool(team.tag));if(team.tag){h.fields(team.tag->incoming.slot,team.tag->kind,team.tag->startup_tick,team.tag->from_burst);travel(team.tag->incoming.travel);
            h.add(bool(team.tag->forced_exit));if(team.tag->forced_exit)travel(*team.tag->forced_exit);}
        h.add(team.regular_order);
        for(const auto& d:team.regular_departures){h.add(bool(d));if(d){h.fields(d->slot,d->instance);h.effect(d->playback);}}
        h.add(bool(team.departing));if(team.departing){h.add(team.departing->slot);travel(team.departing->travel);}
        const auto& intro=s.presentation.actors[side];h.fields(intro.variant,intro.initial_pose,intro.pose,intro.facing_right);
        h.add(bool(intro.intro));if(intro.intro)h.effect(*intro.intro);
    }
    h.add(s.effects.size());for(const auto& effect:s.effects)h.effect(effect);
    return h.value;
}

void advance_online_frame(const std::array<skullgirls::NetInput,2>& inputs,bool replay){
    struct ReplayScope {bool& target;bool old;~ReplayScope(){target=old;}} replay_scope{rollback_replaying,rollback_replaying};
    rollback_replaying=replay;
    std::array<PracticeInput,2> decoded{};unsigned commands=0;
    for(unsigned side=0;side<2;++side){auto n=skullgirls::online_input(inputs[side]);decoded[side]={n.held,n.edges};commands|=n.commands&~online_previous_commands[side];online_previous_commands[side]=n.commands;}
    if((commands&1) && practice_presentation.phase!=PracticePresentation::Phase::results)practice_paused=!practice_paused;
    advance_netplay_frame(decoded,replay);
    ++online_simulation_frame;
    if(versus_match.match_over && practice_presentation.phase==PracticePresentation::Phase::results && !online_end_frame)online_end_frame=online_simulation_frame;
    if(online_competitive && practice_presentation.phase==PracticePresentation::Phase::results && !versus_match.match_over && practice_presentation.tick>=180){
        practice_keys_held={};practice_keys_previous={};practice_attack_edges={};practice_paused=false;
        next_effect_id=1;reset_practice();start_practice_intro();
    }
}
skullgirls::NetplaySession::Callbacks online_callbacks(){
    auto cb=netplay_callbacks([](const auto& inputs){std::array<PracticeInput,2> decoded{};for(unsigned i=0;i<2;++i){const auto n=skullgirls::online_input(inputs[i]);decoded[i]={n.held,n.edges};}return decoded;},online_state_checksum);
    cb.advance=[this](const auto& inputs,bool replay){advance_online_frame(inputs,replay);};return cb;
}

void open_online(bool quick=false){
    online_open=true;online_screen=OnlineScreen::connection;online_cursor=quick?7:4;online_error.clear();
    if(online_connection.valid())online_error="Finishing the cancelled connection...";
    training=TrainingView::none;local_versus=false;network_mode=false;online_competitive=false;
}
void connect_online(unsigned role){
    if(online_connection.valid())return;
    const auto address=online_fields[0],compatibility=online_compatibility;const auto directory=game_data;
    // Quick Match and Browse still need a syntactically valid v3 hello.
    const std::string room=role>=4?"ROUGH-CUT-AUTO-01":online_fields[2];
    try{
        const auto& digits=online_fields[1];
        const unsigned port=!digits.empty() && digits.size()<=5 && digits.find_first_not_of("0123456789")==std::string::npos
            ?unsigned(std::stoul(digits)):0;
        if(!port || port>65535)throw std::invalid_argument("Enter a port from 1 to 65535.");
        if(online_fields[3].find_first_not_of(' ')==std::string::npos)
            throw std::invalid_argument("Enter a display name.");
        if(room.size()<16 || room.size()>32)
            throw std::invalid_argument("Room code must be 16-32 letters, digits, hyphens or underscores.");
        const int delay=int(std::min(10u,original_setting_int("OPT_INT_GGPO_DELAY",2)));
        online_cancelled=false;online_error="Verifying game data and connecting...";
        online_connection=std::async(std::launch::async,[address,room,compatibility,directory,port,role,delay,security=online_security](){
            auto label=compatibility.empty()?skullgirls::online_asset_fingerprint(directory):compatibility;
            auto transport=std::make_shared<skullgirls::TcpNetplayTransport>(address,std::uint16_t(port),room,label,delay,10000,security,role);
            return OnlineConnection{std::move(transport),std::move(label)};
        });
    }catch(const std::exception& e){online_error=e.what();}
}
void stop_online_match(bool restore_menu_music=true){
    // A local cancellation can be followed by a server stop for the same
    // match. Only the first transition owns the selection or match audio.
    const bool had_match_audio=online_selecting||online_rules||network_mode;
    if(practice_load.valid())online_aborted_loading=true;
    if(network_mode)replay_confirm_online(online_session?unsigned(std::max(0,online_session->stats().confirmed+1)):online_spectator_frame);
    replay_reset_online();
    online_session.reset();online_protocol.reset();online_rules.reset();online_competitive=false;
    online_loaded=online_started=online_result_sent=false;network_mode=false;practice_paused=false;
    online_held=online_controller=online_edges=online_commands=0;online_previous_commands={};online_help=online_command_list=false;
    online_chatting=false;online_chat_draft.clear();
    training=TrainingView::none;online_selecting=false;
    if(had_match_audio&&audio){
        audio->stop_combat();audio->clear_opponent_voices();
        if(restore_menu_music)audio->music("menu_intro","menu_loop");
    }
}
void return_online_lobby(){
    stop_online_match();online_open=true;online_screen=OnlineScreen::lobby;
}
void leave_online(){
    stop_online_match();online_lobby.reset();online_epoch.reset();online_open=false;online_cancelled=true;online_last_side=256;
}
void fail_online(const std::exception& e){
    online_error=e.what();leave_online();online_open=true;online_screen=OnlineScreen::connection;online_cursor=4;
}
void choose_online_team(){
    if(!online_lobby || online_lobby->state().side>1)return;
    online_lobby->ready(false);online_open=false;online_selecting=true;local_versus=false;start_character_select();
    team_size[0]=int(online_local_selection.team.count);
}
void close_online_selection(){
    online_selecting=false;online_open=true;online_screen=OnlineScreen::lobby;
    training=TrainingView::none;if(audio)audio->music("menu_intro","menu_loop");
}
void finish_online_selection(){
    const auto count=fighters[0].size();if(!count)return;
    online_local_selection.team.count=unsigned(count);
    for(unsigned slot=0;slot<count;++slot){online_local_selection.team.fighters[slot]=unsigned(fighters[0][slot]);online_local_selection.team.colors[slot]=unsigned(locked_colors[0][slot]);}
    online_local_selection.time=original_time_limit();online_local_selection.rounds=original_setting_int("OPT_INT_NUM_ROUNDS",3);
    online_local_selection.team_rounds=original_setting_int("OPT_INT_NUM_ROUNDS_TEAMS",1);
    online_lobby->select(online_local_selection);close_online_selection();
}
void load_online_match(const skullgirls::OnlineMatch& match){
    online_aborted_loading=false;
    online_chatting=false;online_chat_draft.clear();online_error.clear();
    online_rules=match;online_epoch=match.epoch;online_competitive=true;local_versus=false;network_mode=false;
    online_open=false;online_selecting=false;online_loaded=online_started=online_result_sent=false;online_wait=0;
    online_next_checksum=60;online_spectator_frame=0;online_help=false;
    for(unsigned side=0;side<2;++side){
        fighters[side].clear();locked_colors[side].clear();team_size[side]=int(match.teams[side].count);
        for(unsigned slot=0;slot<match.teams[side].count;++slot){
            const auto id=match.teams[side].fighters[slot],color=match.teams[side].colors[slot];
            if(id>=roster.size() || !*roster[id] || id==10 || color>=palettes[id].size())throw std::runtime_error("Peer selected an unavailable fighter or palette");
            fighters[side].push_back(int(id));locked_colors[side].push_back(color);
        }
    }
    const auto stage=std::find_if(stages.begin(),stages.end(),[&](const auto& s){return s.id==match.stage;});
    if(stage==stages.end())throw std::runtime_error("The agreed stage is not installed");
    stage_selection.reset();stage_selection.resolved=std::size_t(stage-stages.begin());
    versus_match={};start_practice();
}
void finish_online_loading(){
    if(!online_lobby || !online_rules)return;
    begin_netplay_match(online_rules->seed);online_competitive=true;versus_match={};
    online_previous_commands={};online_held=online_controller=online_edges=online_commands=0;
    online_simulation_frame=online_end_frame=0;
    if(online_lobby->state().side<2){
        const auto remote=1-online_lobby->state().side;
        if(const auto& voices=online_lobby->voices()[remote]){
            auto preferences=audio_preferences;
            for(unsigned i=0;i<roster.size();++i){preferences.character_japanese[roster[i]]=(*voices)[i*2]!=0;preferences.character_alternate[roster[i]]=(*voices)[i*2+1];}
            set_opponent_voice_preferences(preferences,remote);
        }
    }
    // Install effective voice choices before intro/setup capture, as the
    // replay loader 005BF370 does through 005AB1F0 before entering the match.
    reset_practice();start_practice_intro();
    online_loaded=true;online_lobby->loaded();
}
void start_online_session(){
    if(!online_lobby || !online_rules || online_started)return;
    online_started=true;const auto side=online_lobby->state().side;
    if(side>1)return; // Spectators advance confirmed inputs without prediction/save states.
    skullgirls::OriginalNetplayProtocol::Config config;config.magic=std::uint16_t((online_rules->seed+side*131u)%65535+1);
    config.local_delay=online_rules->delay[side];config.remote_delay=online_rules->delay[1-side];
    config.local_side=side;
    config.notify_after=1500;config.disconnect_timeout=10000;
    const auto seed=online_rules->seed^unsigned(side+1);
    online_protocol=std::make_shared<skullgirls::OriginalNetplayProtocol>(online_lobby,config,skullgirls::online_milliseconds,
        [random=seed]()mutable{random=random*1664525u+1013904223u;return random;},
        [this](auto event,int value){if(online_session)online_session->notify(event,value);});
    auto tap=std::make_shared<skullgirls::OnlineInputTransport>(online_protocol,online_lobby);
    online_session=std::make_unique<skullgirls::NetplaySession>(side,online_callbacks(),tap,config.local_delay,config.remote_delay,
        int(skullgirls::settings_offline_delay(original_setting_int("OPT_INT_OFFLINE_FRAME_DELAY",0),true,unsigned(config.local_delay))));
    online_protocol->start();
}
void online_tick(){
    try{
        if(online_connection.valid() && online_connection.wait_for(std::chrono::seconds(0))==std::future_status::ready){
            if(online_cancelled){
                // Consume the abandoned future without reopening the menu on error.
                try{online_compatibility=online_connection.get().compatibility;}catch(const std::exception&){}
                online_error.clear();
                return;
            }
            auto result=online_connection.get();online_compatibility=result.compatibility;
            online_lobby=std::make_shared<skullgirls::OnlineLobby>(result.transport);online_lobby->name(online_fields[3]);online_error.clear();online_screen=OnlineScreen::lobby;online_cursor=0;online_last_side=256;
        }
        if(!online_lobby)return;
        online_lobby->poll();
        if(online_lobby->take_stopped()){return_online_lobby();online_error=online_lobby->notice();}
        const auto& state=online_lobby->state();
        if(state.role==5){
            online_screen=OnlineScreen::browser;online_open=true;
            if(online_cursor>=online_lobby->rooms().size())online_cursor=0;
            return;
        }
        if(state.side!=online_last_side){
            online_last_side=state.side;
            online_cursor=state.side<2?0:3;
            if(state.side<2){if(online_local_selection.stage.empty()&&!stages.empty())online_local_selection.stage=stages.front().id;
                online_local_selection.time=original_time_limit();online_local_selection.rounds=original_setting_int("OPT_INT_NUM_ROUNDS",3);
                online_local_selection.team_rounds=original_setting_int("OPT_INT_NUM_ROUNDS_TEAMS",1);online_lobby->select(online_local_selection);
                skullgirls::NetPacket voices(42);for(unsigned i=0;i<roster.size();++i){
                    const auto jp=audio_preferences.character_japanese.find(roster[i]);voices[i*2]=jp!=audio_preferences.character_japanese.end()&&jp->second?1:0;
                    const auto alternate=audio_preferences.character_alternate.find(roster[i]);voices[i*2+1]=alternate!=audio_preferences.character_alternate.end()?std::uint8_t(std::min(255u,alternate->second)):0;}
                online_lobby->voice_preferences(voices);
            }
        }
        if(online_lobby->match() && online_lobby->match()->epoch!=online_epoch){
            // A spectator can receive a replacement in the same poll as a
            // stop or before catching up to the result. Retire even a fully
            // loaded match so the hosts cannot tick it during the next load.
            if(practice_load.valid()){
                if(online_rules)return_online_lobby();
                return;
            }
            if(online_rules)stop_online_match(false); // Direct handoff skips the lobby track.
            load_online_match(*online_lobby->match());
            return;
        }
        if(!online_loaded || practice_load.valid() || !online_rules)return;
        if(online_lobby->running() && !online_started)start_online_session();
        if(!online_started)return;
        if(state.side>1){
            skullgirls::OnlineConfirmedInput frame;unsigned count=0;
            const bool catching_up=online_lobby->confirmed_backlog()>6;
            const auto budget=catching_up?online_spectator_budget:1;
            while(count++<budget && online_lobby->take_confirmed(frame)){
                if(frame.frame!=online_spectator_frame)throw std::runtime_error("Spectator stream diverged");
                advance_online_frame(frame.inputs,catching_up);++online_spectator_frame;
                replay_confirm_online(online_spectator_frame);
            }
        }else if(online_session && !online_lobby->final_result()){
            online_session->idle();
            replay_confirm_online(unsigned(std::max(0,online_session->stats().confirmed+1)));
            if(online_protocol->stats().disconnected)throw std::runtime_error("Opponent connection timed out");
            if(online_wait)--online_wait;
            else{
                const auto result=online_session->step(skullgirls::online_input(online_held|online_controller,online_edges,online_commands));
                if(result==skullgirls::NetplaySession::Result::disconnected)throw std::runtime_error("Opponent disconnected");
                if(result==skullgirls::NetplaySession::Result::advanced){
                    online_edges=online_commands=0;
                    const auto stats=online_session->stats();const auto net=online_protocol->stats();
                    const int advantage=net.received_frame-stats.frame+int(net.round_trip_ms*60/2000);
                    online_protocol->set_frame_advantage(advantage);
                    const auto wait=online_session->recommend_frame_wait(advantage,net.remote_advantage);
                    if(stats.frame%40==0)online_wait=unsigned(wait);
                }
                replay_confirm_online(unsigned(std::max(0,online_session->stats().confirmed+1)));
            }
            // idle() can confirm a checksum or result while time sync holds
            // the next simulation step. Report it before a peer can leave.
            while(auto hash=online_session->confirmed_checksum(int(online_next_checksum))){online_lobby->checksum(online_next_checksum,*hash);online_next_checksum+=60;}
            if(versus_match.match_over && practice_presentation.phase==PracticePresentation::Phase::results && !online_result_sent){
                const auto result_frame=online_end_frame;
                if(result_frame && online_session->stats().confirmed+1>=int(result_frame)){
                    const auto defeated=practice_presentation.defeated;const int winner=defeated[0]==defeated[1]?-1:defeated[0]?1:0;
                    online_lobby->result(result_frame,winner,true);online_result_sent=true;
                }
            }
        }
        if(online_lobby->final_result() && (state.side<2 || online_spectator_frame>=online_lobby->final_result()->frame)){
            const int winner=online_lobby->final_result()->winner;
            return_online_lobby();
            online_cursor=state.side<2?2:3;
            online_error=winner<0?"Match drawn.":"Player "+std::to_string(winner+1)+" wins.";
            online_error+=state.side<2?" Ready to rematch or choose Next Challenger.":" Waiting for the next match.";
        }
    }catch(const std::exception& e){fail_online(e);}
}

static char online_character(WPARAM key){
    if(key>='A'&&key<='Z')return char(key);if(key>='0'&&key<='9')return char(key);
    if(key==0xbe||key=='.')return '.';if(key=='_')return '_';
    if(key==0xbd||key=='-')return GetKeyState(VK_SHIFT)<0?'_':'-';if(key==0x20)return ' ';return 0;
}
bool online_input(WPARAM key,bool repeated){
    try{return handle_online_input(key,repeated);}
    catch(const std::exception& e){fail_online(e);return true;}
}
void request_online_exit(){
    // Escape and controller Select can both arrive before the next lobby
    // poll. Send one request and keep a spectator's next menu untouched.
    if(menu_handoff)return;
    consume_menu_transition();
    if(!online_lobby||online_lobby->state().side>1){leave_online();return;}
    online_lobby->return_to_lobby();
    // A queued GO can race cancellation even after the worker has sent
    // Loaded. Only an already running session needs to wait for Stop.
    if(!online_started)return_online_lobby();
}
bool handle_online_input(WPARAM key,bool repeated){
    if(online_selecting)return false;
    if(online_rules && !online_loaded){
        if(key==VK_ESCAPE&&!repeated)request_online_exit();
        return true;
    }
    if(network_mode && online_loaded){
        const auto command=controls_gameplay_command(key,true);
        if(command!=key) {
            controls_key_event(key,true);
            struct AliasScope {bool& flag;bool old;~AliasScope(){flag=old;}} alias{dispatching_controller,dispatching_controller};
            dispatching_controller=true;
            return handle_online_input(command,repeated);
        }
        if(online_command_list){
            if((key==VK_ESCAPE||key==0x71)&&!repeated){online_command_list=false;pause_page.reset();return true;}
            command_input(key,key==VK_RETURN||key=='A'||key=='Z',key==VK_ESCAPE||key=='X'||key=='S');return true;
        }
        if(key==VK_ESCAPE&&!repeated){request_online_exit();return true;}
        if(key==0x70&&!repeated){online_help=!online_help;return true;}
        if(key==0x71&&!repeated){online_command_list=true;online_held=online_controller=0;pause_page=PauseOption::commands;command_page=CommandPage::menu;command_menu_cursor=command_character_cursor=command_move_cursor=0;return true;}
        if(key==VK_RETURN&&!repeated){if(online_lobby->state().side<2)online_commands|=1;return true;}
        if(online_lobby->state().side<2 && !online_help){
            if(!dispatching_controller) {
                controls_key_event(key,true);
                const auto held=controls_keyboard_input(0).held;
                if(!repeated)online_edges|=held&~online_held&0x3f0u;
                online_held=held;
            }
        }
        return true;
    }
    if(!online_open)return false;
    if(online_screen==OnlineScreen::assists&&!online_chatting){
        // Both lobby seats choose their own team on the local P1 device.
        // The editor runs before the general menu input conversion.
        key=controls_menu_key(key,0);
        if(key=='S'||key=='X')key=VK_ESCAPE;
    }
    if(key==VK_ESCAPE&&!repeated){
        consume_menu_transition();
        if(online_chatting){online_chatting=false;online_chat_draft.clear();return true;}
        if(online_screen==OnlineScreen::assists){online_screen=OnlineScreen::lobby;online_cursor=1;return true;}
        if(online_connection.valid()){online_cancelled=true;online_open=false;return true;}leave_online();return true;}
    if(online_connection.valid())return true;
    if(online_chatting){
        if(key==VK_RETURN&&!repeated){consume_menu_transition();if(!online_chat_draft.empty())online_lobby->chat(online_chat_draft);online_chat_draft.clear();online_chatting=false;}
        else if(key==VK_BACK&&!online_chat_draft.empty())online_chat_draft.pop_back();
        else if(auto c=online_character(key);c&&online_chat_draft.size()<160)online_chat_draft+=c;
        return true;
    }
    if(online_screen==OnlineScreen::connection){
        if(key==0x72 && !repeated){
            using Mode=skullgirls::NetSecurity;
            online_security=online_security==Mode::automatic?Mode::tls:online_security==Mode::tls?Mode::lan:Mode::automatic;
            online_error.clear();return true;
        }
        if(key==VK_UP||key==VK_DOWN||key==9){online_cursor=(online_cursor+(key==VK_UP?8:1))%9;return true;}
        if(online_cursor<4){
            auto& value=online_fields[online_cursor];if(key==VK_BACK&&!value.empty())value.pop_back();
            else if(key==VK_RETURN)online_cursor=(online_cursor+1)%9;
            else if(auto c=online_character(key);c){
                if(online_cursor==0 && value.size()<253 && c!=' ' && c!='_')value+=c;
                if(online_cursor==1 && value.size()<5 && c>='0'&&c<='9')value+=c;
                if(online_cursor==2 && value.size()<32 && c!=' ' && c!='.')value+=c;
                if(online_cursor==3 && value.size()<24)value+=c;
            }
        }else if(!repeated&&(key==VK_RETURN||key=='A'||key=='Z'))connect_online(unsigned(online_cursor-3));
        return true;
    }
    if(online_screen==OnlineScreen::browser){
        const auto count=online_lobby->rooms().size();
        if((key==VK_UP||key==VK_DOWN)&&count)online_cursor=(online_cursor+(key==VK_UP?count-1:1))%count;
        else if(key=='R'&&!repeated)online_lobby->request_rooms();
        else if((key==VK_RETURN||key=='A'||key=='Z'||key=='S')&&!repeated&&count){
            online_fields[2]=online_lobby->rooms()[online_cursor%count].key;online_lobby.reset();
            online_screen=OnlineScreen::connection;online_cursor=key=='S'?6:5;connect_online(unsigned(online_cursor-3));
        }
        return true;
    }
    if(online_screen==OnlineScreen::assists){
        if(key==VK_UP||key==VK_DOWN)online_cursor=(online_cursor+(key==VK_UP?3:1))%4;
        else if(online_cursor<3 && (key==VK_LEFT||key==VK_RIGHT)){auto& assist=online_assist_draft[online_cursor];assist=(assist+(key==VK_LEFT?8:1))%9;}
        else if(!repeated&&(key==VK_RETURN||key=='A'||key=='Z')){
            consume_menu_transition();
            auto selection=online_local_selection;
            selection.team.assists=online_assist_draft;
            online_lobby->select(selection);
            online_local_selection=std::move(selection);
            online_screen=OnlineScreen::lobby;online_cursor=1;
        }
        return true;
    }
    if(key==VK_UP||key==VK_DOWN){
        if(online_lobby->state().side>1)online_cursor=online_cursor==3?5:3;
        else online_cursor=(online_cursor+(key==VK_UP?5:1))%6;
        return true;
    }
    if(!repeated&&(key==VK_RETURN||key=='A'||key=='Z')){
        // The desktop hosts drain keyboard input before polling the pad.
        // A second confirmation belongs to the same visible lobby action.
        consume_menu_transition();
        if(online_cursor==0)choose_online_team();
        else if(online_cursor==1 && online_lobby->state().side<2){
            online_lobby->ready(false);online_assist_draft=online_local_selection.team.assists;
            online_screen=OnlineScreen::assists;online_cursor=0;
        }
        else if(online_cursor==2 && online_lobby->state().side<2)online_lobby->ready(!online_lobby->state().ready[online_lobby->state().side]);
        else if(online_cursor==3){online_chatting=true;online_chat_draft.clear();}
        else if(online_cursor==4 && online_lobby->state().side<2)online_lobby->return_to_lobby();
        else if(online_cursor==5)leave_online();
    }
    return true;
}
void online_key_up(WPARAM key){
    if(dispatching_controller)return;
    controls_key_event(key,false);
    online_held=controls_keyboard_input(0).held;
}
void paint_online(Gdiplus::Graphics& dc)const{
    if(background)dc.DrawImage(background.get(),0,0,1280,720);
    Gdiplus::SolidBrush shade(Gdiplus::Color(232,18,16,25));dc.FillRectangle(&shade,100.f,38.f,1080.f,674.f);
    Gdiplus::SolidBrush gold(Gdiplus::Color(255,216,166,83)),highlight(Gdiplus::Color(50,216,166,83));
    dc.FillRectangle(&gold,100.f,38.f,1080.f,3.f);
    dc.FillRectangle(&highlight,100.f,115.f,1080.f,1.f);
    dc.FillRectangle(&highlight,100.f,669.f,1080.f,1.f);
    const auto heading=online_screen==OnlineScreen::browser?L"BROWSE LOBBIES":
        online_screen==OnlineScreen::assists?L"CHOOSE ASSISTS":
        online_screen==OnlineScreen::lobby?L"MATCH LOBBY":L"ONLINE MULTIPLAYER";
    draw_text(dc,heading,{155,59,490,46},32,Gdiplus::StringAlignmentNear);
    if(online_lobby){
        const auto context=online_screen==OnlineScreen::browser?online_fields[0]+":"+online_fields[1]:
            online_lobby->state().role==4?std::string("Quick Match"):online_fields[2];
        draw_text(dc,online_wide(context).c_str(),{640,68,485,35},18,Gdiplus::StringAlignmentFar);
    }
    const auto row=[&](std::size_t i,const std::wstring& text,float y){
        if(online_cursor==i){
            dc.FillRectangle(&highlight,155.f,y,970.f,35.f);
            dc.FillRectangle(&gold,155.f,y,5.f,35.f);
        }
        draw_text(dc,text.c_str(),{170,y+3,940,31},21,Gdiplus::StringAlignmentNear);
    };
    if(online_screen==OnlineScreen::connection){
        constexpr std::array<const wchar_t*,4> labels{L"Server name or IP",L"Port",L"Room code",L"Display name"};
        for(unsigned i=0;i<4;++i){
            const float y=140+float(i)*42;
            row(i,labels[i],y);
            auto value=online_wide(online_fields[i])+(online_cursor==i?L"_":L"");
            if(value.size()>38)value=L"..."+value.substr(value.size()-35);
            draw_text(dc,value.c_str(),{396,y+3,720,31},21,Gdiplus::StringAlignmentNear);
        }
        dc.FillRectangle(&highlight,155.f,310.f,970.f,1.f);
        constexpr std::array<const wchar_t*,5> actions{L"Create Lobby",L"Join Lobby / Challenger Queue",L"Spectate Lobby",L"Quick Match",L"Browse Lobbies"};
        constexpr std::array<const wchar_t*,5> hints{L"Open a room on the running host",L"Play next if both seats are taken",
            L"Watch without joining the queue",L"Find a compatible opponent",L"See available rooms on this host"};
        for(unsigned i=0;i<5;++i){
            const float y=328+float(i)*42;
            row(i+4,actions[i],y);
            draw_text(dc,hints[i],{580,y+6,528,28},17,Gdiplus::StringAlignmentFar);
        }
        using Mode=skullgirls::NetSecurity;
        const auto mode=online_security==Mode::automatic?
            (skullgirls::netplay_uses_tls(online_fields[0],online_security)?L"Auto (TLS)":L"Auto (local, unencrypted)"):
            online_security==Mode::tls?L"TLS required":L"Trusted LAN (unencrypted)";
        draw_text(dc,(std::wstring(L"F3   Connection mode    ")+mode).c_str(),{125,543,1030,28},19,Gdiplus::StringAlignmentCenter);
        const auto tip=online_cursor==2?L"Use 16 to 32 letters, digits, hyphens or underscores. Room codes appear in Browse Lobbies.":
            online_cursor>=7?L"Quick Match and Browse Lobbies only need the server address, port and your display name.":
            L"Use the name on the host certificate for Internet play. Use 127.0.0.1 for a local host.";
        draw_text(dc,tip,{125,579,1030,38},18,Gdiplus::StringAlignmentCenter);
    }else if(online_screen==OnlineScreen::browser){
        draw_text(dc,L"Room code",{170,130,460,32},21,Gdiplus::StringAlignmentNear);
        draw_text(dc,L"Players",{650,130,110,32},21,Gdiplus::StringAlignmentNear);
        draw_text(dc,L"Watching",{775,130,135,32},21,Gdiplus::StringAlignmentNear);
        draw_text(dc,L"Status",{930,130,180,32},21,Gdiplus::StringAlignmentNear);
        const auto& rooms=online_lobby->rooms();const auto first=online_cursor>=10?online_cursor-9:0;
        constexpr std::array<const wchar_t*,4> phases{L"In lobby",L"Loading",L"Playing",L"Results"};
        for(std::size_t i=first;i<std::min(first+10,rooms.size());++i){
            const auto& room=rooms[i];const float y=175+float(i-first)*38;
            row(i,L"",y);
            draw_text(dc,online_wide(room.key).c_str(),{170,y+3,475,31},18,Gdiplus::StringAlignmentNear);
            draw_text(dc,(std::to_wstring(room.players)+L" / 2").c_str(),{650,y+3,110,31},21,Gdiplus::StringAlignmentNear);
            draw_text(dc,std::to_wstring(room.spectators).c_str(),{775,y+3,135,31},21,Gdiplus::StringAlignmentNear);
            draw_text(dc,room.phase<phases.size()?phases[room.phase]:L"Unknown",{930,y+3,180,31},21,Gdiplus::StringAlignmentNear);
        }
        draw_text(dc,L"Enter to join or queue     S to spectate     R to refresh",{155,576,970,32},20,Gdiplus::StringAlignmentCenter);
        if(rooms.empty())draw_text(dc,L"No compatible rooms. Create one, or press R to refresh.",{170,190,940,40},22,Gdiplus::StringAlignmentCenter);
    }else if(online_screen==OnlineScreen::assists){
        constexpr std::array<const wchar_t*,3> strength{L"Light",L"Medium",L"Heavy"};
        for(unsigned i=0;i<3;++i){const auto a=online_assist_draft[i];const auto id=online_local_selection.team.fighters[i];
            row(i,L"Slot "+std::to_wstring(i+1)+L" ("+(id<roster.size()?online_wide(roster[id]):L"")+L"): Special "+std::to_wstring(a/3+1)+L" / "+strength[a%3],180+i*58.f);}
        row(3,L"Save and Return",390);
        draw_text(dc,L"Choose an assist for each character. Only occupied team slots are used.",{155,500,970,70},22,Gdiplus::StringAlignmentCenter);
    }else if(online_lobby){
        const auto& state=online_lobby->state();
        for(unsigned side=0;side<2;++side){
            auto text=L"P"+std::to_wstring(side+1)+L"  "+online_wide(state.names[side])+L"  "+(state.ready[side]?L"READY":L"Not ready");
            if(online_lobby->selections()[side]){const auto& s=*online_lobby->selections()[side];text+=L"  [";for(unsigned i=0;i<s.team.count;++i){const auto id=s.team.fighters[i];if(id<roster.size())text+=online_wide(roster[id])+L" ";}text+=L"]";}
            draw_text(dc,text.c_str(),{160,135+side*44.f,960,38},22,Gdiplus::StringAlignmentNear);
        }
        if(online_lobby->selections()[0]){const auto& s=*online_lobby->selections()[0];const auto text=L"Stage: "+online_wide(s.stage)+L"   Time: "+std::to_wstring(s.time)+L"   Rounds: "+std::to_wstring(s.rounds)+L" (teams "+std::to_wstring(s.team_rounds)+L")";draw_text(dc,text.c_str(),{160,226,960,30},19,Gdiplus::StringAlignmentNear);}
        const auto seat=state.side<2?L"You are Player "+std::to_wstring(state.side+1):state.queue_position?L"Challenger queue position "+std::to_wstring(state.queue_position):L"Spectating";
        const auto info=seat+L"     Wins: "+std::to_wstring(state.wins[0])+L" - "+std::to_wstring(state.wins[1])
            +L"     Delay: "+std::to_wstring(state.delays[0])+L" / "+std::to_wstring(state.delays[1])+L" frames"
            +L"     Watching: "+std::to_wstring(state.spectators)+L"     Host: "+std::to_wstring(online_lobby->ping_ms())+L" ms";
        draw_text(dc,info.c_str(),{160,267,960,30},19,Gdiplus::StringAlignmentNear);
        if(state.side<2){
            const std::array<const wchar_t*,6> actions{state.side?L"Choose Team":L"Choose Team / Stage",L"Choose Assists",
                state.ready[state.side]?L"Cancel Ready":state.phase==3?L"Ready for Rematch":L"Ready",
                L"Chat",L"Return to Lobby / Next Challenger",L"Leave Lobby"};
            for(unsigned i=0;i<6;++i)row(i,actions[i],300+float(i)*35);
        }else{
            row(3,L"Chat",325);row(5,L"Leave Lobby",367);
            draw_text(dc,state.queue_position?L"You will play when a seat opens. Watch the current players while you wait.":
                L"You will automatically watch the next match when both players are ready.",{170,431,940,58},19,Gdiplus::StringAlignmentNear);
        }
        const auto& lines=online_lobby->chat_log();
        float y=518;for(std::size_t i=lines.size()>5?lines.size()-5:0;i<lines.size();++i){
            draw_text(dc,online_wide(lines[i]).c_str(),{160,y,960,23},16,Gdiplus::StringAlignmentNear);y+=20;
        }
    }
    const auto status=online_chatting?L"Chat: "+online_wide(online_chat_draft):online_wide(online_error);
    draw_text(dc,status.c_str(),{135,620,1010,44},18,Gdiplus::StringAlignmentCenter);
    const std::wstring controls=online_chatting?L"Enter to send     Backspace to edit     Esc to cancel":
        online_screen==OnlineScreen::assists?settings_footer(0):
        online_screen==OnlineScreen::connection?L"Up / Down to select     Enter to confirm     Backspace to edit     Esc to go back":
        L"Up / Down to select     Enter to confirm     Esc to go back";
    draw_text(dc,controls.c_str(),{110,678,1060,28},18,Gdiplus::StringAlignmentCenter);
}
void paint_online_status(Gdiplus::Graphics& dc)const{
    if(!online_lobby)return;
    std::wstring status;
    if(online_lobby->state().side>1)status=L"SPECTATING — Esc: leave";
    else if(!online_started || (online_protocol&&!online_protocol->stats().synchronized))status=L"Waiting for opponent / synchronizing...";
    else if(practice_paused)status=L"PAUSED — Enter: resume    Esc: lobby";
    else status=L"ONLINE — Enter: pause    F1: controls    F2: moves    Esc: lobby";
    if(online_session){const auto s=online_session->stats();status+=L"    Peer: "+std::to_wstring(online_protocol->stats().round_trip_ms)+L" ms    Rollbacks: "+std::to_wstring(s.rollbacks);}
    draw_text(dc,status.c_str(),{90,686,1100,27},17,Gdiplus::StringAlignmentCenter);
    if(online_command_list)paint_practice_pause(dc);
    if(online_help){Gdiplus::SolidBrush shade(Gdiplus::Color(235,15,12,20));dc.FillRectangle(&shade,225.f,210.f,830.f,250.f);
        draw_text(dc,L"Arrow keys: move    A / S / D: punches    Z / X / C: kicks\nUse your normal button combinations for tags, assists and throws.\nYour first connected controller controls your assigned player.\nEnter: synchronized pause    Esc: return to lobby\nF1: close controls (match continues)",{250,235,780,205},23,Gdiplus::StringAlignmentCenter);}
}
